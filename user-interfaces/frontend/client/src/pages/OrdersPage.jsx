import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../contexts/AppContext';
import { groupBuyService } from '../services/groupBuyService';
import { deliveryService } from '../services/deliveryService';
import Header from '../components/Header';
import PaymentModal from '../components/PaymentModal';
import { usePaymentPolling } from '../hooks/usePaymentPolling';
import { ExternalLink, Loader, AlertCircle, CheckCircle, XCircle, LogOut } from 'lucide-react';
import { Package as PackageIcon } from 'lucide-react';

const OrdersPage = () => {
  const navigate = useNavigate();
  const { user } = useApp();
  const [activeTab, setActiveTab] = useState('ongoing');
  const [paymentLinks, setPaymentLinks] = useState([]);
  const [deliveryStatuses, setDeliveryStatuses] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [leavingGroup, setLeavingGroup] = useState(null);
  const [confirmingDelivery, setConfirmingDelivery] = useState(null);

  // Payment flow states
  const [paymentModalOpen, setPaymentModalOpen] = useState(false);
  const [paymentInfo, setPaymentInfo] = useState(null);
  const [pollingTempId, setPollingTempId] = useState(null);
  const [shouldPoll, setShouldPoll] = useState(false);

  // Payment polling hook
  const { isPolling } = usePaymentPolling(
    user?.id,
    pollingTempId,
    shouldPoll,
    (response) => {
      console.log('✅ Balance payment successful:', response);
      setTimeout(() => {
        window.location.reload();
      }, 2000);
    },
    (error) => {
      console.error('❌ Balance payment error:', error);
      alert('Payment verification failed. Please refresh the page to see updated status.');
      setPaymentModalOpen(false);
      setShouldPoll(false);
    }
  );

  // Fetch payment links and delivery statuses
  useEffect(() => {
    const fetchOrderData = async () => {
      if (!user || !user.id) {
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError(null);
        
        console.log('🔍 Fetching order data for user:', user.id);

        // Fetch payment links
        const paymentData = await groupBuyService.getUserPaymentLinks(user.id);
        console.log('✅ Payment links data:', paymentData);
        setPaymentLinks(paymentData.payments || []);

        // Fetch delivery statuses only for COMPLETED groups
        const deliveryPromises = (paymentData.payments || [])
          .filter(payment => payment.group_status === 'COMPLETED')
          .map(async (payment) => {
            try {
              const deliveryStatus = await deliveryService.getBuyerDelivery(
                payment.group_id,
                user.id
              );
              return {
                group_id: payment.group_id,
                ...deliveryStatus
              };
            } catch (err) {
              console.log(`No delivery info for group ${payment.group_id}`);
              return null;
            }
          });

        const deliveryResults = await Promise.all(deliveryPromises);
        
        // Convert to object keyed by group_id
        const deliveryMap = {};
        deliveryResults.forEach(result => {
          if (result) {
            deliveryMap[result.group_id] = result;
          }
        });
        
        console.log('✅ Delivery statuses:', deliveryMap);
        setDeliveryStatuses(deliveryMap);

      } catch (err) {
        console.error('❌ Error fetching order data:', err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchOrderData();
  }, [user]);

  // Prepare orders data
  const orders = paymentLinks.map(payment => {
    const deliveryData = deliveryStatuses[payment.group_id];

    return {
      id: payment.group_id,
      group_id: payment.group_id,
      group_name: payment.group_name,
      quantity: 1, // You might want to add this to the backend response
      subtotal: payment.amount_due || 0,
      group_status: payment.group_status,
      payment_status: payment.payment_status,
      payment_link: payment.payment_link,
      temp_id: payment.temp_id,

      // Delivery data (only for COMPLETED groups)
      recipient_delivery_status: deliveryData?.recipient_delivery_status,
      recipient_confirm_status: deliveryData?.recipient_confirm_status,
    };
  });

  // Filter orders by tab
  const filteredOrders = orders.filter(order => {
    if (activeTab === 'cancelled') {
      return order.group_status === 'CANCELLED';
    }
    if (activeTab === 'past') {
      return order.group_status === 'COMPLETED' && 
             (order.recipient_confirm_status === 'confirm' || 
              order.recipient_confirm_status === 'auto_confirm');
    }
    // ongoing: OPEN, FINALISED, or COMPLETED with pending confirmation
    return order.group_status !== 'CANCELLED' && 
           !(order.group_status === 'COMPLETED' && 
             (order.recipient_confirm_status === 'confirm' || 
              order.recipient_confirm_status === 'auto_confirm'));
  });

  const getGroupStatusColor = (status) => {
    switch (status) {
      case 'OPEN': return 'bg-blue-100 text-blue-700';
      case 'FINALISED': return 'bg-orange-100 text-orange-700';
      case 'COMPLETED': return 'bg-green-100 text-green-700';
      case 'CANCELLED': return 'bg-red-100 text-red-700';
      default: return 'bg-gray-100 text-gray-700';
    }
  };

  const getPaymentStatusColor = (status) => {
    switch (status) {
      case 'Groupbuy not finalised yet': return 'bg-blue-100 text-blue-700';
      case 'Balance Payment Pending': return 'bg-yellow-100 text-yellow-700';
      case 'Paid': return 'bg-green-100 text-green-700';
      case 'Groupbuy completed': return 'bg-green-100 text-green-700';
      case 'Groupbuy cancelled': return 'bg-red-100 text-red-700';
      case 'Refunded': return 'bg-purple-100 text-purple-700';
      default: return 'bg-gray-100 text-gray-700';
    }
  };

  const getDeliveryStatusColor = (status) => {
    switch (status) {
      case 'pending': return 'bg-gray-100 text-gray-700';
      case 'in_transit': return 'bg-blue-100 text-blue-700';
      case 'delivered': return 'bg-green-100 text-green-700';
      case 'failed': return 'bg-red-100 text-red-700';
      default: return 'bg-gray-100 text-gray-700';
    }
  };

  const handlePaymentClick = (order) => {
    if (!order.payment_link) {
      alert('Payment link not available');
      return;
    }

    console.log('💳 Starting balance payment for group:', order.group_id);

    // Open payment link in new tab
    window.open(order.payment_link, '_blank');

    // Show payment modal
    setPaymentInfo({
      product_name: order.group_name,
      quantity: order.quantity,
      amount: order.subtotal,
      payment_link: order.payment_link,
    });
    setPaymentModalOpen(true);

    // Start polling
    setPollingTempId(order.temp_id || order.group_id);
    setShouldPoll(true);
  };

  const handleCloseModal = () => {
    const confirmClose = window.confirm(
      'Are you sure you want to close? Your payment may still be processing. You can refresh this page to see updates.'
    );
    if (confirmClose) {
      setPaymentModalOpen(false);
      setShouldPoll(false);
    }
  };

  const handleLeaveGroup = async (order) => {
    if (!order.group_id || !user?.id) {
      alert('Invalid order or user information');
      return;
    }

    if (!window.confirm('Are you sure you want to leave this group? Your deposit will be refunded.')) {
      return;
    }

    try {
      setLeavingGroup(order.group_id);
      
      console.log('🚪 Leaving group:', {
        user_id: user.id,
        group_id: order.group_id
      });

      const response = await groupBuyService.leaveGroup(user.id, order.group_id);

      alert(response.message || 'Successfully left the group. Your deposit will be refunded.');
      window.location.reload();

    } catch (error) {
      console.error('❌ Error leaving group:', error);
      alert(`Failed to leave group:\n${error.response?.data?.detail || error.message}`);
    } finally {
      setLeavingGroup(null);
    }
  };

  const handleConfirmDelivery = async (order, decision) => {
    if (!order.group_id || !user?.id) {
      alert('Invalid order or user information');
      return;
    }

    const confirmMessage = decision === 'confirm' 
      ? 'Confirm that you have received the item in good condition?'
      : 'Report a problem with this delivery?';

    if (!window.confirm(confirmMessage)) {
      return;
    }

    try {
      setConfirmingDelivery(order.group_id);
      
      console.log('📤 Submitting delivery decision:', {
        groupbuy_id: order.group_id,
        user_id: user.id,
        decision
      });

      await deliveryService.submitBuyerDecision(
        order.group_id,
        user.id,
        decision
      );

      alert(decision === 'confirm' 
        ? 'Thank you! Delivery confirmed successfully.' 
        : 'Problem reported. We will investigate this issue.'
      );

      // Refresh delivery status
      const deliveryStatus = await deliveryService.getBuyerDelivery(
        order.group_id,
        user.id
      );

      setDeliveryStatuses(prev => ({
        ...prev,
        [order.group_id]: deliveryStatus
      }));

    } catch (error) {
      console.error('❌ Error submitting decision:', error);
      alert(`Failed to submit decision:\n${error.message}`);
    } finally {
      setConfirmingDelivery(null);
    }
  };

  const getDeliveryDisplay = (order) => {
    // Only show delivery info for COMPLETED groups
    if (order.group_status !== 'COMPLETED') {
      return <span className="text-gray-400 text-xs">-</span>;
    }

    if (!order.recipient_delivery_status) {
      return <span className="text-gray-400 text-xs">Pending</span>;
    }

    return (
      <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getDeliveryStatusColor(order.recipient_delivery_status)}`}>
        {order.recipient_delivery_status}
      </span>
    );
  };

  const getActionButton = (order) => {
    // Priority 1: OPEN group - Leave Group button
    if (order.group_status === 'OPEN') {
      return (
        <button
          onClick={() => handleLeaveGroup(order)}
          disabled={leavingGroup === order.group_id}
          className="bg-red-600 text-white px-4 py-2 rounded-lg font-semibold hover:bg-red-700 flex items-center gap-2 disabled:bg-gray-300"
        >
          {leavingGroup === order.group_id ? (
            <>
              <Loader className="w-4 h-4 animate-spin" />
              Leaving...
            </>
          ) : (
            <>
              <LogOut className="w-4 h-4" />
              Leave Group
            </>
          )}
        </button>
      );
    }

    {/*
    // // Priority 2: FINALISED + Balance Payment Pending - Complete Payment
    // if (order.group_status === 'FINALISED' && 
    //     order.payment_status === 'Balance Payment Pending' && 
    //     order.payment_link) {
    //   return (
    //     <button
    //       onClick={() => handlePaymentClick(order)}
    //       disabled={isPolling}
    //       className="bg-amber-800 text-white px-4 py-2 rounded-lg font-semibold hover:bg-amber-900 flex items-center gap-2 disabled:bg-gray-300"
    //     >
    //       {isPolling ? (
    //         <>
    //           <Loader className="w-4 h-4 animate-spin" />
    //           Processing...
    //         </>
    //       ) : (
    //         <>
    //           Complete Payment
    //           <ExternalLink className="w-4 h-4" />
    //         </>
    //       )}
    //     </button>
    //   );
    // }
    */}

    // Priority 3: Group is full capacity (FINALISED)
    if (order.group_status === 'FINALISED') {
      return (
        <div className="flex gap-2">
          <button
            onClick={() => handleConfirmDelivery(order, 'confirm')}
            disabled={confirmingDelivery === order.group_id}
            className="bg-green-600 text-white px-4 py-2 rounded-lg font-semibold hover:bg-green-700 flex items-center gap-2 disabled:bg-gray-300"
          >
            {confirmingDelivery === order.group_id ? (
              <>
                <Loader className="w-4 h-4 animate-spin" />
                Confirming...
              </>
            ) : (
              <>
                <CheckCircle className="w-4 h-4" />
                Confirm Delivery
              </>
            )}
          </button>
          <button
            onClick={() => handleConfirmDelivery(order, 'fail')}
            disabled={confirmingDelivery === order.group_id}
            className="bg-red-600 text-white px-4 py-2 rounded-lg font-semibold hover:bg-red-700 flex items-center gap-2 disabled:bg-gray-300"
          >
            <XCircle className="w-4 h-4" />
            Report Issue
          </button>
        </div>
      );
    }

    // Priority 4: COMPLETED + Paid (waiting for delivery)
    if (order.group_status === 'COMPLETED' && order.payment_status === 'Paid') {
      return (
        <span className="text-blue-600 font-semibold flex items-center gap-2">
          <Loader className="w-4 h-4 animate-spin" />
          Awaiting Delivery
        </span>
      );
    }

    // Priority 5: Confirmed delivery
    if (order.recipient_confirm_status === 'confirm' || 
        order.recipient_confirm_status === 'auto_confirm') {
      return (
        <span className="text-green-600 font-semibold flex items-center gap-2">
          <CheckCircle className="w-4 h-4" />
          Completed
        </span>
      );
    }

    // Priority 6: Failed/Issue reported
    if (order.recipient_confirm_status === 'fail' || 
        order.recipient_confirm_status === 'auto_fail') {
      return (
        <span className="text-red-600 font-semibold flex items-center gap-2">
          <XCircle className="w-4 h-4" />
          Issue Reported
        </span>
      );
    }

    // Default: No action needed
    return <span className="text-gray-400 text-sm">-</span>;
  };

  if (!user) {
    return (
      <>
        <Header />
        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 text-center">
            <p className="text-yellow-800 mb-4">Please log in to view your orders</p>
            <button
              onClick={() => navigate('/login')}
              className="bg-amber-800 text-white px-6 py-2 rounded-lg hover:bg-amber-900"
            >
              Go to Login
            </button>
          </div>
        </div>
      </>
    );
  }

  return (
    <>
      <Header />
      <div className="max-w-7xl mx-auto px-6 py-8">
        <h1 className="text-3xl font-bold mb-6">My Orders</h1>

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6 flex items-center gap-3">
            <AlertCircle className="w-5 h-5 text-red-600" />
            <p className="text-red-800">{error}</p>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-6 text-center">
            <Loader className="w-8 h-8 animate-spin mx-auto mb-3 text-blue-600" />
            <p className="text-blue-800">Loading order information...</p>
          </div>
        )}

        {/* Tabs */}
        <div className="flex gap-8 border-b border-gray-200 mb-6">
          {['ongoing', 'past', 'cancelled'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`pb-4 font-semibold capitalize ${
                activeTab === tab ? 'border-b-2 border-black text-black' : 'text-gray-500'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>

        {/* Orders Table */}
        {filteredOrders.length === 0 ? (
          <div className="bg-gray-50 rounded-xl p-12 text-center">
            <PackageIcon className="w-16 h-16 mx-auto text-gray-400 mb-4" />
            <p className="text-gray-600 text-lg mb-2">No orders found</p>
            <button
              onClick={() => navigate('/explore')}
              className="bg-amber-800 text-white px-6 py-2 rounded-lg hover:bg-amber-900"
            >
              Start Shopping
            </button>
          </div>
        ) : (
          <div className="bg-white rounded-xl shadow-sm overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 border-b border-gray-200">
                  <tr>
                    <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Order No.</th>
                    <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Group Name</th>
                    <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Quantity</th>
                    {/* <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Subtotal</th> */}
                    <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Group Status</th>
                    {/* <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Payment Status</th>
                    <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Delivery Status</th> */}
                    <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredOrders.map((order) => (
                    <tr key={order.id} className="border-b border-gray-200 hover:bg-gray-50">
                      <td className="px-6 py-4 font-semibold">#{order.id}</td>
                      <td className="px-6 py-4">
                        <div className="font-medium">{order.group_name || 'N/A'}</div>
                      </td>
                      <td className="px-6 py-4">{order.quantity}</td>
                      {/* <td className="px-6 py-4">
                        <div className="font-semibold">${order.subtotal.toFixed(2)}</div>
                      </td> */}
                      <td className="px-6 py-4">
                        <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getGroupStatusColor(order.group_status)}`}>
                          {order.group_status}
                        </span>
                      </td>
                      {/* <td className="px-6 py-4">
                        <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getPaymentStatusColor(order.payment_status)}`}>
                          {order.payment_status}
                        </span>
                      </td> */}
                      {/* <td className="px-6 py-4">
                        {getDeliveryDisplay(order)}
                      </td> */}
                      <td className="px-6 py-4">{getActionButton(order)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>

      {/* Payment Modal */}
      <PaymentModal
        isOpen={paymentModalOpen}
        paymentInfo={paymentInfo}
        onClose={handleCloseModal}
      />
    </>
  );
};

export default OrdersPage;