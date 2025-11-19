import React, { useState, useEffect } from 'react';
import { ArrowLeft, User, Calendar, Activity, FileText, Image as ImageIcon, Download } from 'lucide-react';
import { api } from '../api';

const PatientDashboard = ({ studyId, patientId, onBack }) => {
  const [patient, setPatient] = useState(null);
  const [parameters, setParameters] = useState([]);
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (studyId && patientId) {
      fetchPatientData();
    }
  }, [studyId, patientId]);

  const fetchPatientData = async () => {
    try {
      // Fetch all patients and find the specific one
      const patientsRes = await api.studies.patients.list(studyId);
      const foundPatient = patientsRes.data.find(p => p.patient_id === patientId);
      setPatient(foundPatient);

      // Fetch all files and filter by patient
      const filesRes = await api.studies.get(studyId);
      const patientFiles = (filesRes.data.files || []).filter(f => f.patient_id === patientId);
      setFiles(patientFiles);

      // Fetch parameters for this patient
      const paramsRes = await api.studies.parameters.available(studyId);
      setParameters(paramsRes.data);

      setLoading(false);
    } catch (error) {
      console.error('Error fetching patient data:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  if (!patient) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-700 mb-2">Patient not found</h2>
          <button onClick={onBack} className="text-blue-600 hover:underline">
            Go back
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div className="flex items-center gap-4">
              <button
                onClick={onBack}
                className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <ArrowLeft className="w-5 h-5 text-gray-600" />
              </button>
              <div className="flex items-center gap-3 sm:gap-4">
                <div className="w-12 h-12 sm:w-16 sm:h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
                  <User className="w-6 h-6 sm:w-8 sm:h-8 text-white" />
                </div>
                <div>
                  <h1 className="text-xl sm:text-2xl font-bold text-gray-900">{patient.name}</h1>
                  <div className="flex flex-wrap items-center gap-2 sm:gap-4 mt-1 text-xs sm:text-sm text-gray-600">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-4 h-4" />
                      {patient.age} years old
                    </span>
                    <span className="hidden sm:inline">•</span>
                    <span>{patient.gender}</span>
                    <span className="hidden sm:inline">•</span>
                    <span className="text-blue-600 font-medium">{patient.group_name || 'No Group'}</span>
                  </div>
                </div>
              </div>
            </div>

            <button className="flex items-center gap-2 px-3 sm:px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors text-sm">
              <Download className="w-4 h-4" />
              <span className="hidden sm:inline">Export Report</span>
              <span className="sm:hidden">Export</span>
            </button>
          </div>

          {/* Stats Cards */}
          <div className="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-3 sm:gap-4">
            <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl p-4 border border-blue-200">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-blue-700 font-medium uppercase">Patient ID</span>
                <User className="w-4 h-4 text-blue-600" />
              </div>
              <div className="text-lg sm:text-2xl font-bold text-blue-900">{patient.patient_id}</div>
            </div>

            <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl p-4 border border-purple-200">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-purple-700 font-medium uppercase">Parameters</span>
                <Activity className="w-4 h-4 text-purple-600" />
              </div>
              <div className="text-lg sm:text-2xl font-bold text-purple-900">{parameters.length}</div>
            </div>

            <div className="bg-gradient-to-br from-orange-50 to-orange-100 rounded-xl p-4 border border-orange-200">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-orange-700 font-medium uppercase">Files</span>
                <FileText className="w-4 h-4 text-orange-600" />
              </div>
              <div className="text-lg sm:text-2xl font-bold text-orange-900">{files.length}</div>
            </div>

            <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-xl p-4 border border-green-200">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-green-700 font-medium uppercase">Added</span>
                <Calendar className="w-4 h-4 text-green-600" />
              </div>
              <div className="text-sm font-bold text-green-900">
                {new Date(patient.added_at).toLocaleDateString()}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Parameters Section */}
          <div className="bg-white rounded-xl shadow-md p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
              <Activity className="w-5 h-5 text-purple-600" />
              Lab Parameters
            </h3>
            {parameters.length === 0 ? (
              <p className="text-gray-500 text-center py-8">No parameters available</p>
            ) : (
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {parameters.slice(0, 20).map((param, idx) => (
                  <div key={idx} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                    <div>
                      <p className="font-medium text-gray-900">{param.parameter_name}</p>
                      {param.unit && (
                        <p className="text-xs text-gray-500">Unit: {param.unit}</p>
                      )}
                    </div>
                    {param.value && (
                      <span className="text-lg font-bold text-blue-600">{param.value}</span>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Files Section */}
          <div className="bg-white rounded-xl shadow-md p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
              <ImageIcon className="w-5 h-5 text-blue-600" />
              Uploaded Files
            </h3>
            {files.length === 0 ? (
              <p className="text-gray-500 text-center py-8">No files uploaded</p>
            ) : (
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {files.map((file, idx) => (
                  <div key={idx} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                    <div className="flex items-center gap-3 flex-1 min-w-0">
                      <FileText className="w-5 h-5 text-gray-400 flex-shrink-0" />
                      <div className="flex-1 min-w-0">
                        <p className="font-medium text-gray-900 truncate">{file.filename}</p>
                        <p className="text-xs text-gray-500">
                          {file.uploaded_at && new Date(file.uploaded_at).toLocaleDateString()}
                        </p>
                      </div>
                    </div>
                    <button className="p-2 hover:bg-gray-200 rounded-lg transition-colors">
                      <Download className="w-4 h-4 text-gray-600" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Additional Info */}
        <div className="mt-6 bg-white rounded-xl shadow-md p-6">
          <h3 className="text-lg font-bold text-gray-900 mb-4">Patient Information</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4 sm:gap-6">
            <div>
              <p className="text-sm text-gray-500 mb-1">Full Name</p>
              <p className="font-semibold text-gray-900">{patient.name}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500 mb-1">Age</p>
              <p className="font-semibold text-gray-900">{patient.age} years</p>
            </div>
            <div>
              <p className="text-sm text-gray-500 mb-1">Gender</p>
              <p className="font-semibold text-gray-900">{patient.gender}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500 mb-1">Patient ID</p>
              <p className="font-semibold text-gray-900">{patient.patient_id}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500 mb-1">Group</p>
              <p className="font-semibold text-gray-900">{patient.group_name || 'Ungrouped'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500 mb-1">Added Date</p>
              <p className="font-semibold text-gray-900">
                {new Date(patient.added_at).toLocaleDateString()}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PatientDashboard;
