import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { groupBuyService } from '../services/groupBuyService';

/**
 * Custom hook to poll payment status
 * @param {number} userId - User ID
 * @param {string|number} tempId - Temporary ID or Group Buy ID for polling
 * @param {boolean} shouldPoll - Whether polling should be active
 * @param {function} onSuccess - Callback when payment succeeds
 * @param {function} onError - Callback when polling fails
 * @returns {object} - { isPolling, status, error }
 */
export const usePaymentPolling = (userId, tempId, shouldPoll, onSuccess, onError) => {
  const [isPolling, setIsPolling] = useState(false);
  const [status, setStatus] = useState(null);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const pollIntervalRef = useRef(null);
  const startTimeRef = useRef(null);
  const timeoutRef = useRef(null);

  useEffect(() => {
    if (!shouldPoll || !userId || !tempId) {
      return;
    }

    console.log('🔄 Starting payment polling...', { userId, tempId });
    setIsPolling(true);
    setStatus('PENDING');
    startTimeRef.current = Date.now();

    // Polling function
    const pollPaymentStatus = async () => {
      try {
        console.log('📡 Polling payment status...', { userId, tempId });

        const response = await groupBuyService.getPaymentStatus({
          user_id: parseInt(userId),
          temp_id: tempId,
        });

        console.log('✅ Poll response:', response);
        setStatus(response.status);

        // Handle different statuses
        if (response.status === 'SUCCESS') {
          console.log('✅ Payment successful!', response);
          clearPolling();
          setIsPolling(false);

          // Store success info in sessionStorage
          sessionStorage.setItem('payment_success', JSON.stringify({
            type: response.type,
            group_id: response.group_id,
            temp_id: response.temp_id,
            timestamp: new Date().toISOString()
          }));

          // Call success callback if provided
          if (onSuccess) {
            onSuccess(response);
          }

          // Redirect to success page
          if (response.redirect_url) {
            const url = new URL(response.redirect_url);

            // Extract only the path + query
            const relativePath = url.pathname + url.search;

            console.log("Redirecting to:", relativePath);

            navigate(relativePath);
          }
          else {
            navigate('/payment/success');
          }
        } else if (response.status === 'PENDING') {
          console.log('⏳ Payment still pending...');
          // Continue polling
        } else if (response.status === 'ERROR' || response.status === 'UNKNOWN') {
          console.error('❌ Payment error or unknown status:', response);
          clearPolling();
          setIsPolling(false);
          setError(response.message || 'Payment status unknown');

          if (onError) {
            onError(response);
          }
        }
      } catch (err) {
        console.error('❌ Error polling payment status:', err);
        // Don't stop polling on network errors, just log them
        console.log('⚠️ Continuing to poll despite error...');
      }
    };

    // Start polling immediately
    pollPaymentStatus();

    // Set up interval for polling every 3 seconds
    pollIntervalRef.current = setInterval(pollPaymentStatus, 3000);

    // Set up 10-minute timeout
    const TIMEOUT_MS = 10 * 60 * 1000; // 10 minutes
    timeoutRef.current = setTimeout(() => {
      console.log('⏰ Payment polling timeout reached (10 minutes)');
      clearPolling();
      setIsPolling(false);
      setError('Payment confirmation timed out. Please check your orders page.');

      if (onError) {
        onError({ status: 'TIMEOUT', message: 'Payment polling timed out' });
      }
    }, TIMEOUT_MS);

    // Cleanup function
    return () => {
      clearPolling();
    };
  }, [shouldPoll, userId, tempId]);

  const clearPolling = () => {
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current);
      pollIntervalRef.current = null;
    }
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current);
      timeoutRef.current = null;
    }
  };

  const stopPolling = () => {
    console.log('🛑 Manually stopping payment polling');
    clearPolling();
    setIsPolling(false);
  };

  return {
    isPolling,
    status,
    error,
    stopPolling,
  };
};

export default usePaymentPolling;