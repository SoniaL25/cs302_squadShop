import React from 'react';
import { Loader, ExternalLink, Clock } from 'lucide-react';

const PaymentModal = ({ isOpen, paymentInfo, onClose }) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl p-8 max-w-md w-full mx-4 shadow-2xl">
        {/* Header */}
        <div className="text-center mb-6">
          <div className="bg-blue-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
            <ExternalLink className="w-8 h-8 text-blue-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-800 mb-2">
            Complete Your Payment
          </h2>
          <p className="text-gray-600">
            A payment window has been opened in a new tab
          </p>
        </div>

        {/* Payment Details */}
        {paymentInfo && (
          <div className="bg-blue-50 rounded-lg p-4 mb-6">
            <div className="space-y-2">
              {paymentInfo.product_name && (
                <div className="flex justify-between">
                  <span className="text-gray-600">Product:</span>
                  <span className="font-semibold">{paymentInfo.product_name}</span>
                </div>
              )}
              {paymentInfo.quantity && (
                <div className="flex justify-between">
                  <span className="text-gray-600">Quantity:</span>
                  <span className="font-semibold">{paymentInfo.quantity}</span>
                </div>
              )}
              {paymentInfo.amount && (
                <div className="flex justify-between">
                  <span className="text-gray-600">Amount:</span>
                  <span className="font-semibold text-amber-800">
                    ${paymentInfo.amount.toFixed(2)}
                  </span>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Processing Status */}
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
          <div className="flex items-start gap-3">
            <Loader className="w-5 h-5 text-yellow-600 animate-spin mt-0.5 flex-shrink-0" />
            <div>
              <p className="text-sm font-semibold text-yellow-800 mb-1">
                Processing Payment
              </p>
              <p className="text-xs text-yellow-700">
                Please complete the payment in the new tab. This page will automatically update once payment is confirmed.
              </p>
            </div>
          </div>
        </div>

        {/* Timeout Warning */}
        <div className="flex items-center gap-2 text-sm text-gray-500 mb-6">
          <Clock className="w-4 h-4" />
          <span>Payment session expires in 10 minutes</span>
        </div>

        {/* Instructions */}
        <div className="text-sm text-gray-600 mb-6">
          <p className="mb-2">If the payment window didn't open:</p>
          <ol className="list-decimal list-inside space-y-1 ml-2">
            <li>Check if pop-ups are blocked</li>
            <li>Click the button below to retry</li>
          </ol>
        </div>

        {/* Action Buttons */}
        <div className="space-y-3">
          {paymentInfo?.payment_link && (
            <button
              onClick={() => window.open(paymentInfo.payment_link, '_blank')}
              className="w-full bg-amber-800 text-white py-3 rounded-lg font-semibold hover:bg-amber-900 transition flex items-center justify-center gap-2"
            >
              <ExternalLink className="w-4 h-4" />
              Open Payment Window
            </button>
          )}
          
          {onClose && (
            <button
              onClick={onClose}
              className="w-full border border-gray-300 py-3 rounded-lg font-semibold hover:bg-gray-50 transition"
            >
              Cancel
            </button>
          )}
        </div>

        {/* Footer Note */}
        <p className="text-xs text-gray-500 text-center mt-4">
          Do not close this window until payment is complete
        </p>
      </div>
    </div>
  );
};

export default PaymentModal;