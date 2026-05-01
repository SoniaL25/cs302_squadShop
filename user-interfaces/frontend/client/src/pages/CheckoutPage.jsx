import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation } from '@apollo/client';
import { ChevronLeft, X, Check, Info } from 'lucide-react';
import { REDUCE_STOCK } from '../graphql/queries';
import { useApp } from '../contexts/AppContext';
import Header from '../components/Header';

const CheckoutPage = () => {
  const navigate = useNavigate();
  const { user, cart } = useApp();
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    name: user?.name || '',
    email: user?.email || '',
    country: '',
    city: '',
    state: '',
    zip: '',
    address: ''
  });

  const [reduceStockMutation] = useMutation(REDUCE_STOCK);

  const cartItem = cart[0] || {};
  const subtotal = (cartItem.price * cartItem.quantity) || 0;
  const shippingFee = 18.10;
  const total = subtotal + shippingFee;

  const handleConfirmOrder = async () => {
    if (step === 1) {
      try {
        await reduceStockMutation({
          variables: {
            input: {
              productId: cartItem.groupId,
              quantity: cartItem.quantity
            }
          }
        });
        setStep(2);
      } catch (error) {
        console.error('Error reducing stock:', error);
        alert('Order confirmation failed. Please try again.');
      }
    }
  };

  return (
    <>
      <Header />
      <div className="max-w-6xl mx-auto px-6 py-8">
        <div className="flex items-center justify-between mb-8">
          <button
            onClick={() => navigate('/orders')}
            className="flex items-center gap-2 text-gray-600 hover:text-black"
          >
            <ChevronLeft className="w-5 h-5" />
            Back To Orders
          </button>
          <button
            onClick={() => navigate('/explore')}
            className="flex items-center gap-2 text-red-600 hover:text-red-700"
          >
            <X className="w-5 h-5" />
            Cancel
          </button>
        </div>

        <div className="flex items-center justify-center gap-8 mb-12">
          {[1, 2].map((num) => (
            <div key={num} className="flex items-center gap-4">
              <div className={`flex items-center gap-3 ${num <= step ? 'opacity-100' : 'opacity-50'}`}>
                <div className={`w-12 h-12 rounded-full flex items-center justify-center font-bold text-lg ${
                  num <= step ? 'bg-black text-white' : 'bg-gray-300 text-gray-600'
                }`}>
                  {num}
                </div>
                <span className="font-semibold">
                  {num === 1 ? 'Personal details' : 'Complete'}
                </span>
              </div>
              {num < 2 && <div className={`w-24 h-0.5 ${num < step ? 'bg-black' : 'bg-gray-300'}`} />}
            </div>
          ))}
        </div>

        {step === 2 ? (
          <div className="max-w-2xl mx-auto text-center">
            <div className="bg-green-100 w-24 h-24 rounded-full flex items-center justify-center mx-auto mb-6">
              <Check className="w-12 h-12 text-green-600" />
            </div>
            <h2 className="text-3xl font-bold mb-8">Order Confirmed</h2>
            
            <div className="bg-white rounded-xl shadow-lg p-8 text-left mb-6">
              <div className="flex justify-between items-center mb-6 pb-4 border-b">
                <h3 className="font-bold text-lg">Order Details</h3>
                <div className="text-right">
                  <div className="text-sm text-gray-600">{new Date().toLocaleDateString()}</div>
                  <div className="text-sm text-gray-600">Order ID: #{Date.now().toString().slice(-4)}</div>
                </div>
              </div>

              <table className="w-full mb-6">
                <thead>
                  <tr className="border-b">
                    <th className="text-left py-2 text-sm text-gray-600">Product</th>
                    <th className="text-center py-2 text-sm text-gray-600">Quantity</th>
                    <th className="text-right py-2 text-sm text-gray-600">Price</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td className="py-3">{cartItem.product}</td>
                    <td className="text-center py-3">{cartItem.quantity}</td>
                    <td className="text-right py-3 font-semibold">${cartItem.price}</td>
                  </tr>
                </tbody>
              </table>

              <div className="space-y-2 pt-4 border-t">
                <div className="flex justify-between">
                  <span className="text-gray-600">Subtotal:</span>
                  <span className="font-semibold">${subtotal.toFixed(2)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Shipping Fee:</span>
                  <span className="font-semibold">${shippingFee.toFixed(2)}</span>
                </div>
                <div className="flex justify-between pt-2 border-t">
                  <span className="text-gray-600">Total Amount:</span>
                  <span className="font-bold text-lg">${total.toFixed(2)}</span>
                </div>
              </div>
            </div>

            <button
              onClick={() => navigate('/explore')}
              className="w-full bg-black text-white py-4 rounded-lg font-semibold hover:bg-gray-800 mb-3"
            >
              Continue Shopping
            </button>
            <button
              onClick={() => navigate('/orders')}
              className="w-full border border-gray-300 py-4 rounded-lg font-semibold hover:bg-gray-50"
            >
              View Order Status
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-3 gap-8">
            <div className="col-span-2 space-y-6">
              <div className="bg-white rounded-xl p-6 shadow-sm">
                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 flex items-start gap-3 mb-6">
                  <Info className="w-5 h-5 text-yellow-600 mt-0.5 flex-shrink-0" />
                  <p className="text-sm text-yellow-800">Please confirm the details of your particulars</p>
                </div>

                <h3 className="font-bold text-lg mb-4">Personal Details</h3>
                <div className="space-y-4 mb-6">
                  <input
                    type="text"
                    value={formData.name}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg bg-gray-100 cursor-not-allowed"
                    placeholder="Full Name"
                    readOnly
                  />
                  <input
                    type="email"
                    value={formData.email}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg bg-gray-100 cursor-not-allowed"
                    placeholder="Email"
                    readOnly
                  />
                </div>

                <h3 className="font-bold text-lg mb-4">Delivery Address</h3>

                <div className="grid grid-cols-2 gap-4">
                  <input
                    type="text"
                    value={formData.country}
                    onChange={(e) => setFormData({ ...formData, country: e.target.value })}
                    className="px-4 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    placeholder="Country"
                  />
                  <input
                    type="text"
                    value={formData.city}
                    onChange={(e) => setFormData({ ...formData, city: e.target.value })}
                    className="px-4 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    placeholder="City"
                  />
                  <input
                    type="text"
                    value={formData.state}
                    onChange={(e) => setFormData({ ...formData, state: e.target.value })}
                    className="px-4 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    placeholder="State"
                  />
                  <input
                    type="text"
                    value={formData.zip}
                    onChange={(e) => setFormData({ ...formData, zip: e.target.value })}
                    className="px-4 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    placeholder="ZIP"
                  />
                  <input
                    type="text"
                    value={formData.address}
                    onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                    className="col-span-2 px-4 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    placeholder="Address"
                  />
                </div>
              </div>
            </div>

            <div className="bg-white rounded-xl p-6 shadow-sm h-fit">
              <h3 className="font-bold text-lg mb-4">Order Summary</h3>
              <div className="space-y-3 mb-4">
                <div className="flex justify-between">
                  <span className="text-gray-600">{cartItem.product}</span>
                  <span className="font-semibold">${cartItem.price}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Quantity:</span>
                  <span>{cartItem.quantity}</span>
                </div>
                <div className="flex justify-between pt-3 border-t">
                  <span className="text-gray-600">Subtotal:</span>
                  <span className="font-semibold">${subtotal.toFixed(2)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Shipping Fee:</span>
                  <span className="font-semibold">${shippingFee.toFixed(2)}</span>
                </div>
              </div>

              <div className="flex justify-between pt-4 border-t mb-6">
                <span className="font-bold">Total:</span>
                <span className="font-bold text-xl">${total.toFixed(2)}</span>
              </div>

              <button
                onClick={handleConfirmOrder}
                className="w-full bg-black text-white py-3 rounded-lg font-semibold hover:bg-gray-800"
              >
                Proceed to Payment
              </button>
            </div>
          </div>
        )}
      </div>
    </>
  );
};

export default CheckoutPage;