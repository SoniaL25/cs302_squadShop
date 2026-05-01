import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, X } from 'lucide-react';
import Header from '../components/Header';

const ConfirmDeliveryPage = () => {
  const navigate = useNavigate();
  const [uploadedImage, setUploadedImage] = useState(null);

  const handleFileInput = (e) => {
    if (e.target.files && e.target.files[0]) {
      const reader = new FileReader();
      reader.onload = (e) => {
        setUploadedImage(e.target.result);
      };
      reader.readAsDataURL(e.target.files[0]);
    }
  };

  const handleConfirm = () => {
    if (!uploadedImage) {
      alert('Please upload an image');
      return;
    }
    alert('Delivery confirmed!');
    navigate('/orders');
  };

  return (
    <>
      <Header />
      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="max-w-lg mx-auto bg-white rounded-2xl shadow-xl p-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold">Order Received</h2>
            <button 
              onClick={() => navigate('/orders')} 
              className="p-2 hover:bg-gray-100 rounded-full"
            >
              <X className="w-6 h-6" />
            </button>
          </div>

          <p className="text-gray-600 mb-6">
            Please upload an image of your product to confirm that you have received it
          </p>

          <div className="border-2 border-dashed rounded-xl p-12 text-center mb-6">
            {uploadedImage ? (
              <img src={uploadedImage} alt="Uploaded" className="max-w-full max-h-64 mx-auto rounded-lg" />
            ) : (
              <>
                <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400" />
                <p className="text-gray-700 font-semibold mb-1">Choose a file, or drag and drop it here</p>
                <p className="text-sm text-gray-500 mb-4">Maximum file size 50mb</p>
                <input
                  type="file"
                  id="fileInput"
                  accept="image/*"
                  onChange={handleFileInput}
                  className="hidden"
                />
                <label
                  htmlFor="fileInput"
                  className="inline-block bg-gray-100 text-gray-700 px-6 py-2 rounded-lg font-semibold hover:bg-gray-200 cursor-pointer"
                >
                  Browse Files
                </label>
              </>
            )}
          </div>

          <button
            onClick={handleConfirm}
            className="w-full bg-black text-white py-3 rounded-lg font-semibold hover:bg-gray-800"
          >
            Confirm
          </button>
        </div>
      </div>
    </>
  );
};

export default ConfirmDeliveryPage;