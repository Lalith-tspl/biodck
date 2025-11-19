import React, { useState, useEffect } from 'react';
import { Image, FileText, File, Download, Eye, User, Folder } from 'lucide-react';

const GalleryTab = ({ studyId }) => {
  const [patients, setPatients] = useState([]);
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [allFiles, setAllFiles] = useState([]);
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPatients();
    fetchAllFiles();
  }, [studyId]);

  useEffect(() => {
    if (selectedPatient && allFiles.length > 0) {
      filterFilesByPatient(selectedPatient.patient_id);
    }
  }, [selectedPatient, allFiles]);

  const fetchPatients = async () => {
    try {
      const response = await fetch(`/api/studies/${studyId}/patients`);
      const data = await response.json();
      setPatients(data);
      if (data.length > 0) {
        setSelectedPatient(data[0]);
      }
      setLoading(false);
    } catch (error) {
      console.error('Error fetching patients:', error);
      setLoading(false);
    }
  };

  const fetchAllFiles = async () => {
    try {
      const response = await fetch(`/api/studies/${studyId}/files`);
      if (!response.ok) {
        setAllFiles([]);
        return;
      }
      const data = await response.json();
      setAllFiles(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error('Error fetching files:', error);
      setAllFiles([]);
    }
  };

  const filterFilesByPatient = (patientId) => {
    const patientFiles = allFiles.filter(file => file.patient_id === patientId);
    setFiles(patientFiles);
  };

  const getFileIcon = (filename) => {
    const ext = filename.split('.').pop().toLowerCase();
    if (['jpg', 'jpeg', 'png', 'gif', 'webp'].includes(ext)) {
      return <Image className="text-blue-500" size={20} />;
    } else if (ext === 'pdf') {
      return <FileText className="text-red-500" size={20} />;
    }
    return <File className="text-gray-500" size={20} />;
  };

  const getFileType = (filename) => {
    const ext = filename.split('.').pop().toLowerCase();
    if (['jpg', 'jpeg', 'png', 'gif', 'webp'].includes(ext)) return 'Image';
    if (ext === 'pdf') return 'PDF';
    return 'Document';
  };

  if (loading) {
    return <div className="text-center py-8">Loading gallery...</div>;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-xl sm:text-2xl font-semibold text-gray-900">Patient Gallery</h2>
          <p className="hidden sm:block text-sm text-gray-600 mt-1">View all uploaded files for each patient</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-4 sm:gap-6">
        {/* Patient List */}
        <div className="md:col-span-1 bg-white rounded-xl border border-gray-200 shadow-sm max-h-96 md:max-h-screen overflow-y-auto">
          <div className="p-4 border-b border-gray-200">
            <h3 className="font-semibold text-gray-900">Patients</h3>
          </div>
          <div className="divide-y divide-gray-100">
            {patients.map((patient) => (
              <button
                key={patient.patient_id}
                onClick={() => setSelectedPatient(patient)}
                className={`w-full p-4 text-left hover:bg-gray-50 transition-colors ${
                  selectedPatient?.patient_id === patient.patient_id ? 'bg-blue-50 border-l-4 border-blue-600' : ''
                }`}
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                    <User className="text-blue-600" size={20} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-gray-900 truncate">{patient.patient_name}</p>
                    <p className="text-xs text-gray-500">
                      {patient.age} yrs • {patient.gender}
                    </p>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Files Grid */}
        <div className="md:col-span-2 lg:col-span-3">
          {selectedPatient ? (
            <div className="bg-white rounded-xl border border-gray-200 shadow-sm">
              <div className="p-6 border-b border-gray-200">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-lg font-bold text-gray-900">{selectedPatient.patient_name}</h3>
                    <p className="text-sm text-gray-600">
                      {selectedPatient.age} years • {selectedPatient.gender} • Group: {selectedPatient.group_name}
                    </p>
                  </div>
                  <div className="px-4 py-2 bg-blue-50 rounded-lg">
                    <span className="text-sm font-medium text-blue-700">{files.length} files</span>
                  </div>
                </div>
              </div>

              <div className="p-6">
                {files.length === 0 ? (
                  <div className="text-center py-12">
                    <Folder className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                    <p className="text-gray-500">No files uploaded for this patient</p>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                    {files.map((file, idx) => (
                      <div
                        key={idx}
                        className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
                      >
                        <div className="flex items-start justify-between mb-3">
                          {getFileIcon(file.filename)}
                          <div className="flex gap-2">
                            <button className="p-1 hover:bg-gray-100 rounded">
                              <Eye size={16} className="text-gray-600" />
                            </button>
                            <button className="p-1 hover:bg-gray-100 rounded">
                              <Download size={16} className="text-gray-600" />
                            </button>
                          </div>
                        </div>
                        
                        {getFileType(file.filename) === 'Image' && file.url && (
                          <div className="mb-3 aspect-video bg-gray-100 rounded overflow-hidden">
                            <img 
                              src={file.url} 
                              alt={file.filename}
                              className="w-full h-full object-cover"
                            />
                          </div>
                        )}
                        
                        <div>
                          <p className="text-sm font-medium text-gray-900 truncate" title={file.filename}>
                            {file.filename}
                          </p>
                          <div className="flex items-center justify-between mt-1">
                            <span className="text-xs text-gray-500">{getFileType(file.filename)}</span>
                            {file.size && (
                              <span className="text-xs text-gray-500">
                                {(file.size / 1024).toFixed(1)} KB
                              </span>
                            )}
                          </div>
                          {file.uploaded_at && (
                            <p className="text-xs text-gray-400 mt-1">
                              {new Date(file.uploaded_at).toLocaleDateString()}
                            </p>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-12 text-center">
              <User className="w-16 h-16 text-gray-300 mx-auto mb-4" />
              <p className="text-gray-500">Select a patient to view their files</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default GalleryTab;
