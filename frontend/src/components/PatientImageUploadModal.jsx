import React, { useState } from 'react';
import { X, Upload, Image as ImageIcon, CheckCircle, AlertCircle } from 'lucide-react';

const PatientImageUploadModal = ({ isOpen, onClose, patients, studyId, onSuccess }) => {
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [files, setFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [results, setResults] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');

  if (!isOpen) return null;

  const filteredPatients = patients.filter(p =>
    p.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    p.patient_id.toString().includes(searchTerm)
  );

  const handleFileSelect = (e) => {
    const selectedFiles = Array.from(e.target.files);
    setFiles(selectedFiles);
  };

  const handleUpload = async () => {
    if (!selectedPatient || files.length === 0) {
      alert('Please select a patient and at least one image');
      return;
    }

    setUploading(true);
    setResults(null);

    try {
      const formData = new FormData();
      files.forEach(file => {
        formData.append('files', file);
      });

      const response = await fetch(
        `/api/studies/${studyId}/patients/${selectedPatient.patient_id}/process-images`,
        {
          method: 'POST',
          body: formData
        }
      );

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const data = await response.json();
      setResults(data);

      if (data.successful > 0) {
        setTimeout(() => {
          onSuccess && onSuccess();
          handleClose();
        }, 2000);
      }
    } catch (error) {
      console.error('Upload error:', error);
      alert(`Failed to process images: ${error.message}`);
    } finally {
      setUploading(false);
    }
  };

  const handleClose = () => {
    setSelectedPatient(null);
    setFiles([]);
    setResults(null);
    setSearchTerm('');
    onClose();
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center">
              <ImageIcon className="w-5 h-5 text-purple-600" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900">Process Medical Images</h2>
              <p className="text-sm text-gray-500">AI-powered image analysis with Gemini</p>
            </div>
          </div>
          <button
            onClick={handleClose}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <X className="w-5 h-5 text-gray-500" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Step 1: Select Patient */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Step 1: Select Patient
            </label>
            <input
              type="text"
              placeholder="🔍 Search by name or ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg mb-3 focus:ring-2 focus:ring-purple-500 focus:border-transparent"
            />
            <div className="border border-gray-200 rounded-lg max-h-48 overflow-y-auto">
              {filteredPatients.length === 0 ? (
                <div className="p-4 text-center text-gray-500">
                  No patients found
                </div>
              ) : (
                filteredPatients.map(patient => (
                  <button
                    key={patient.patient_id}
                    onClick={() => setSelectedPatient(patient)}
                    className={`w-full text-left px-4 py-3 hover:bg-gray-50 transition-colors border-b border-gray-100 last:border-b-0 ${
                      selectedPatient?.patient_id === patient.patient_id
                        ? 'bg-purple-50 border-l-4 border-l-purple-600'
                        : ''
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="font-medium text-gray-900">{patient.name}</div>
                        <div className="text-sm text-gray-500">
                          ID: {patient.patient_id} • {patient.age} yrs • {patient.gender}
                        </div>
                      </div>
                      {selectedPatient?.patient_id === patient.patient_id && (
                        <CheckCircle className="w-5 h-5 text-purple-600" />
                      )}
                    </div>
                  </button>
                ))
              )}
            </div>
          </div>

          {/* Step 2: Upload Images */}
          {selectedPatient && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Step 2: Select Medical Images
              </label>
              <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-purple-400 transition-colors">
                <input
                  type="file"
                  multiple
                  accept="image/*,.jpg,.jpeg,.png,.gif,.bmp"
                  onChange={handleFileSelect}
                  className="hidden"
                  id="image-upload"
                  disabled={uploading}
                />
                <label
                  htmlFor="image-upload"
                  className="cursor-pointer flex flex-col items-center"
                >
                  <Upload className="w-12 h-12 text-gray-400 mb-3" />
                  <p className="text-sm font-medium text-gray-700">
                    Click to upload or drag and drop
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    X-rays, CT scans, MRI, Ultrasound images
                  </p>
                </label>
              </div>

              {files.length > 0 && (
                <div className="mt-3 space-y-2">
                  <p className="text-sm font-medium text-gray-700">
                    Selected: {files.length} image{files.length > 1 ? 's' : ''}
                  </p>
                  <div className="max-h-32 overflow-y-auto space-y-1">
                    {files.map((file, idx) => (
                      <div
                        key={idx}
                        className="flex items-center gap-2 text-sm text-gray-600 bg-gray-50 px-3 py-2 rounded"
                      >
                        <ImageIcon className="w-4 h-4 text-purple-600" />
                        {file.name}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Results */}
          {results && (
            <div className="bg-gray-50 rounded-lg p-4 space-y-2">
              <div className="flex items-center gap-2">
                {results.successful === results.total ? (
                  <CheckCircle className="w-5 h-5 text-green-600" />
                ) : (
                  <AlertCircle className="w-5 h-5 text-yellow-600" />
                )}
                <span className="font-medium text-gray-900">
                  Processing Complete: {results.successful}/{results.total} successful
                </span>
              </div>
              {results.results.map((result, idx) => (
                <div
                  key={idx}
                  className={`text-sm px-3 py-2 rounded ${
                    result.success
                      ? 'bg-green-50 text-green-800'
                      : 'bg-red-50 text-red-800'
                  }`}
                >
                  {result.success ? '✓' : '✗'} {result.filename}
                  {result.analysis && (
                    <span className="ml-2 text-xs">
                      • {result.analysis.image_type || 'Analyzed'}
                    </span>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between p-6 border-t border-gray-200 bg-gray-50">
          <div className="text-sm text-gray-600">
            {selectedPatient && (
              <span>
                Processing for: <strong>{selectedPatient.name}</strong>
              </span>
            )}
          </div>
          <div className="flex gap-3">
            <button
              onClick={handleClose}
              className="px-4 py-2 text-gray-700 hover:bg-gray-200 rounded-lg transition-colors"
              disabled={uploading}
            >
              Cancel
            </button>
            <button
              onClick={handleUpload}
              disabled={!selectedPatient || files.length === 0 || uploading}
              className="px-6 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center gap-2"
            >
              {uploading ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  Processing...
                </>
              ) : (
                <>
                  <ImageIcon className="w-4 h-4" />
                  Process with AI
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PatientImageUploadModal;
