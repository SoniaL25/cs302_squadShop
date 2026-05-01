import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { CheckCircle, XCircle, Clock } from 'lucide-react';
import Header from '../components/Header';

const PaymentReturnPage = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [pendingGroupBuy, setPendingGroupBuy] = useState(null);
  const [status, setStatus] = useState('processing'); // 'processing', 'success', 'failed'

  useEffect(() => {
    // Get pending group buy info from sessionStorage
    const storedData = sessionStorage.getItem('pending_group_buy');
    if (storedData) {
      setPendingGroupBuy(JSON.parse(storedData));
    }

    // Check payment status from URL params
    const paymentStatus = searchParams.get('status') || searchParams.get('payment_status');
    
    if (paymentStatus === 'success' || paymentStatus === 'completed') {
      setStatus('success');
      // Clear pending data
      setTimeout(() => {
        sessionStorage.removeItem('pending_group_buy');
      }, 5000);
    } else if (paymentStatus === 'failed' || paymentStatus === 'cancelled') {
      setStatus('failed');
    }
  }, [searchParams]);

  const handleContinueShopping = () => {
    sessionStorage.removeItem('pending_group_buy');
    navigate('/explore');
  };

  const handleViewOrders = () => {
    sessionStorage.removeItem('pending_group_buy');
    navigate('/orders');
  };

  return (
    <>
      <Header />
      <div className="max-w-3xl mx-auto px-6 py-12">
        {status === 'processing' && (
          <div className="bg-blue-50 rounded-xl p-8 text-center">
            <Clock className="w-16 h-16 mx-auto text-blue-600 mb-4 animate-pulse" />
            <h2 className="text-2xl font-bold text-gray-800 mb-2">Processing Payment</h2>
            <p className="text-gray-600 mb-6">
              Please wait while we confirm your payment...
            </p>
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          </div>
        )}

        {status === 'success' && (
          <div className="bg-green-50 rounded-xl p-8 text-center">
            <CheckCircle className="w-16 h-16 mx-auto text-green-600 mb-4" />
            <h2 className="text-2xl font-bold text-gray-800 mb-2">Payment Successful!</h2>
            <p className="text-gray-600 mb-6">
              Your deposit has been paid and you've successfully joined the group buy.
            </p>

            {pendingGroupBuy && (
              <div className="bg-white rounded-lg p-6 mb-6 text-left">
                <h3 className="font-bold text-lg mb-4">Group Buy Details</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Product:</span>
                    <span className="font-semibold">{pendingGroupBuy.product_name}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Quantity:</span>
                    <span className="font-semibold">{pendingGroupBuy.quantity}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Deposit Paid:</span>
                    <span className="font-semibold text-green-600">
                      ${pendingGroupBuy.deposit_amount?.toFixed(2)}
                    </span>
                  </div>
                </div>
              </div>
            )}

            <div className="flex gap-4 justify-center">
              <button
                onClick={handleViewOrders}
                className="bg-green-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-green-700 transition"
              >
                View My Orders
              </button>
              <button
                onClick={handleContinueShopping}
                className="bg-gray-200 text-gray-800 px-6 py-3 rounded-lg font-semibold hover:bg-gray-300 transition"
              >
                Continue Shopping
              </button>
            </div>
          </div>
        )}

        {status === 'failed' && (
          <div className="bg-red-50 rounded-xl p-8 text-center">
            <XCircle className="w-16 h-16 mx-auto text-red-600 mb-4" />
            <h2 className="text-2xl font-bold text-gray-800 mb-2">Payment Failed</h2>
            <p className="text-gray-600 mb-6">
              Unfortunately, your payment could not be processed. Your stock reservation has been released.
            </p>

            {pendingGroupBuy && (
              <div className="bg-white rounded-lg p-6 mb-6 text-left">
                <h3 className="font-bold text-lg mb-2">Attempted Purchase</h3>
                <p className="text-gray-600">
                  Product: <span className="font-semibold">{pendingGroupBuy.product_name}</span>
                </p>
              </div>
            )}

            <div className="flex gap-4 justify-center">
              <button
                onClick={() => navigate(`/group/${pendingGroupBuy?.product_id}`)}
                className="bg-amber-800 text-white px-6 py-3 rounded-lg font-semibold hover:bg-amber-900 transition"
              >
                Try Again
              </button>
              <button
                onClick={handleContinueShopping}
                className="bg-gray-200 text-gray-800 px-6 py-3 rounded-lg font-semibold hover:bg-gray-300 transition"
              >
                Continue Shopping
              </button>
            </div>
          </div>
        )}
      </div>
    </>
  );
};

export default PaymentReturnPage;