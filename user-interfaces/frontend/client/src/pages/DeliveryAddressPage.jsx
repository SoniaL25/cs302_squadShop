import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useMutation, useQuery } from '@apollo/client';
import { MapPin, User, Home, ChevronLeft, Loader } from 'lucide-react';
import { GET_USER_BY_ID } from '../graphql/queries';
import { CREATE_OR_UPDATE_USER_ADDRESS } from '../graphql/queries';
import { groupBuyService } from '../services/groupBuyService';
import { useApp } from '../contexts/AppContext';
import Header from '../components/Header';
import PaymentModal from '../components/PaymentModal';
import { usePaymentPolling } from '../hooks/usePaymentPolling';

const DeliveryAddressPage = () => {
    const navigate = useNavigate();
    const location = useLocation();
    const { user } = useApp();

    // Get group buy data passed from GroupDetailPage
    const {
        product_id,
        product_name,
        product_quantity,
        max_participants,
        group_id, // If joining existing group
        isJoining, // Flag to determine if creating or joining
    } = location.state || {};

    // Form state
    const [formData, setFormData] = useState({
        street: '',
        city: 'Singapore',
        state: 'Singapore',
        postal_code: '',
        country: 'SG',
    });

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    // Payment flow states
    const [paymentModalOpen, setPaymentModalOpen] = useState(false);
    const [paymentInfo, setPaymentInfo] = useState(null);
    const [pollingTempId, setPollingTempId] = useState(null);
    const [shouldPoll, setShouldPoll] = useState(false);

    // Fetch existing user address
    const { data: userData, loading: loadingUser } = useQuery(GET_USER_BY_ID, {
        variables: { id: user?.id },
        skip: !user?.id,
    });

    // Mutation to create/update address
    const [AddUserAddress] = useMutation(CREATE_OR_UPDATE_USER_ADDRESS);

    // Payment polling hook
    const { isPolling, status: pollStatus, error: pollError } = usePaymentPolling(
        user?.id,
        pollingTempId,
        shouldPoll,
        (response) => {
            console.log('✅ Payment successful callback:', response);
            // Success callback - hook will handle navigation
        },
        (error) => {
            console.error('❌ Payment error callback:', error);
            alert('Payment verification failed. Please check your orders page or try again.');
            setPaymentModalOpen(false);
            setShouldPoll(false);
        }
    );

    // Load existing address if available
    useEffect(() => {
        if (userData?.getUserById?.address) {
            const address = userData.getUserById.address;
            setFormData({
                street: address.street || '',
                city: address.city || 'Singapore',
                state: address.state || 'Singapore',
                postal_code: address.postal_code || '',
                country: address.country || 'SG',
            });
        }
    }, [userData]);

    // Redirect if no group buy data
    useEffect(() => {
        if (!product_id) {
            navigate('/explore');
        }
    }, [product_id, navigate]);

    const handleInputChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: value
        }));
    };

    const validateForm = () => {
        if (!formData.street.trim()) {
            setError('Street address is required');
            return false;
        }
        if (!formData.postal_code.trim()) {
            setError('Postal code is required');
            return false;
        }
        if (formData.postal_code.length !== 6) {
            setError('Singapore postal code must be 6 digits');
            return false;
        }
        return true;
    };

    const handleContinueToPayment = async () => {
        if (!validateForm()) {
            return;
        }

        if (!user || !user.id) {
            setError('Please log in to continue');
            navigate('/login');
            return;
        }

        try {
            setLoading(true);
            setError(null);

            console.log('💾 Saving address for user:', user.id);

            // Save address to User Service
            const { data: addressData } = await AddUserAddress({
                variables: {
                    input: {
                        user_id: parseInt(user.id),
                        street: formData.street,
                        city: formData.city,
                        state: formData.state,
                        postal_code: formData.postal_code,
                        country: formData.country === "Singapore" ? "SG" : formData.country,
                    }
                }
            });

            console.log('✅ Address saved:', addressData);

            // Now create payment session
            if (isJoining && group_id) {
                // Joining existing group
                console.log('🤝 Joining group buy:', group_id);

                const result = await groupBuyService.joinGroupBuy({
                    user_id: parseInt(user.id),
                    group_id: group_id,
                    product_id: product_id,
                    product_quantity: product_quantity,
                });

                console.log('✅ Join group buy response:', result);

                // Open payment link in new tab
                if (result.payment_link) {
                    window.open(result.payment_link, '_blank');
                }

                // Show payment modal
                setPaymentInfo({
                    product_name: product_name,
                    quantity: product_quantity,
                    amount: result.deposit_amount,
                    payment_link: result.payment_link,
                });
                setPaymentModalOpen(true);

                // Start polling with groupbuy_id (as temp_id)
                setPollingTempId(result.temp_id);
                setShouldPoll(true);

            } else {
                // Creating new group
                console.log('🆕 Creating new group buy');

                const result = await groupBuyService.createGroupBuy({
                    user_id: parseInt(user.id),
                    product_id: product_id,
                    product_quantity: product_quantity,
                    max_participants: max_participants,
                });

                console.log('✅ Create group buy response:', result);

                // Open payment link in new tab
                if (result.payment_link) {
                    window.open(result.payment_link, '_blank');
                }

                // Show payment modal
                setPaymentInfo({
                    product_name: product_name,
                    quantity: product_quantity,
                    amount: result.deposit_amount,
                    payment_link: result.payment_link,
                });
                setPaymentModalOpen(true);

                // Start polling with temp_id
                setPollingTempId(result.temp_id);
                setShouldPoll(true);
            }

        } catch (err) {
            console.error('❌ Error:', err);
            setError(err.message || 'Failed to process request');
        } finally {
            setLoading(false);
        }
    };

    const handleCloseModal = () => {
        const confirmClose = window.confirm(
            'Are you sure you want to close? Your payment may still be processing. You can check your orders page for updates.'
        );
        if (confirmClose) {
            setPaymentModalOpen(false);
            setShouldPoll(false);
            navigate('/orders');
        }
    };

    if (!user) {
        return (
            <>
                <Header />
                <div className="max-w-3xl mx-auto px-6 py-8">
                    <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6 text-center">
                        <p className="text-yellow-800 mb-4">Please log in to continue</p>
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

    if (loadingUser) {
        return (
            <>
                <Header />
                <div className="max-w-3xl mx-auto px-6 py-8">
                    <div className="flex items-center justify-center h-96">
                        <div className="text-center">
                            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-amber-800 mx-auto mb-4"></div>
                            <p className="text-gray-600">Loading address...</p>
                        </div>
                    </div>
                </div>
            </>
        );
    }

    return (
        <>
            <Header />
            <div className="max-w-3xl mx-auto px-6 py-8">
                {/* Back Button */}
                <button
                    onClick={() => navigate(-1)}
                    className="flex items-center gap-2 text-gray-600 hover:text-black mb-6"
                    disabled={isPolling}
                >
                    <ChevronLeft className="w-5 h-5" />
                    Back
                </button>

                {/* Header */}
                <div className="mb-8">
                    <h1 className="text-3xl font-bold mb-2 flex items-center gap-3">
                        <MapPin className="w-8 h-8 text-amber-800" />
                        Delivery Address
                    </h1>
                    <p className="text-gray-600">
                        {isJoining
                            ? `Joining group buy for ${product_name}`
                            : `Creating new group buy for ${product_name}`}
                    </p>
                </div>

                {/* Order Summary */}
                <div className="bg-blue-50 rounded-xl p-6 mb-6">
                    <h3 className="font-bold text-lg mb-3">Order Summary</h3>
                    <div className="space-y-2">
                        <div className="flex justify-between">
                            <span className="text-gray-600">Product:</span>
                            <span className="font-semibold">{product_name}</span>
                        </div>
                        <div className="flex justify-between">
                            <span className="text-gray-600">Quantity:</span>
                            <span className="font-semibold">{product_quantity}</span>
                        </div>
                    </div>
                </div>

                {/* Error Message */}
                {error && (
                    <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
                        <p className="text-red-800">{error}</p>
                    </div>
                )}

                {/* Address Form */}
                <div className="bg-white rounded-xl shadow-md p-6 mb-6">
                    <h2 className="text-xl font-bold mb-6 flex items-center gap-2">
                        <Home className="w-6 h-6" />
                        Delivery Address
                    </h2>

                    <div className="space-y-4">
                        {/* User Name (Read-only) */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Name
                            </label>
                            <div className="relative">
                                <User className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
                                <input
                                    type="text"
                                    value={user.name}
                                    disabled
                                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg bg-gray-50"
                                />
                            </div>
                        </div>

                        {/* Street Address */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Street Address *
                            </label>
                            <input
                                type="text"
                                name="street"
                                value={formData.street}
                                onChange={handleInputChange}
                                placeholder="123 Orchard Road"
                                required
                                disabled={isPolling}
                                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-amber-800 focus:border-transparent disabled:bg-gray-100"
                            />
                        </div>

                        {/* City */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                City *
                            </label>
                            <input
                                type="text"
                                name="city"
                                value={formData.city}
                                onChange={handleInputChange}
                                required
                                disabled={isPolling}
                                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-amber-800 focus:border-transparent disabled:bg-gray-100"
                            />
                        </div>

                        {/* State */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                State *
                            </label>
                            <input
                                type="text"
                                name="state"
                                value={formData.state}
                                onChange={handleInputChange}
                                required
                                disabled={isPolling}
                                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-amber-800 focus:border-transparent disabled:bg-gray-100"
                            />
                        </div>

                        {/* Postal Code */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Postal Code *
                            </label>
                            <input
                                type="text"
                                name="postal_code"
                                value={formData.postal_code}
                                onChange={handleInputChange}
                                placeholder="238888"
                                maxLength="6"
                                pattern="[0-9]{6}"
                                required
                                disabled={isPolling}
                                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-amber-800 focus:border-transparent disabled:bg-gray-100"
                            />
                            <p className="text-sm text-gray-500 mt-1">6-digit Singapore postal code</p>
                        </div>

                        {/* Country */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Country *
                            </label>
                            <input
                                type="text"
                                name="country"
                                value={formData.country}
                                onChange={handleInputChange}
                                required
                                disabled={isPolling}
                                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-amber-800 focus:border-transparent disabled:bg-gray-100"
                            />
                        </div>
                    </div>
                </div>

                {/* Continue Button */}
                <button
                    onClick={handleContinueToPayment}
                    disabled={loading || isPolling}
                    className="w-full bg-amber-800 text-white py-4 rounded-lg font-semibold text-lg hover:bg-amber-900 transition disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                >
                    {loading || isPolling ? (
                        <>
                            <Loader className="w-5 h-5 animate-spin" />
                            {isPolling ? 'Processing Payment...' : 'Saving Address...'}
                        </>
                    ) : (
                        <>
                            Continue to Payment
                        </>
                    )}
                </button>

                <p className="text-center text-sm text-gray-500 mt-4">
                    * Required fields
                </p>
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

export default DeliveryAddressPage;