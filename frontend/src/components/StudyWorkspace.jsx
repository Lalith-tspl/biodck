import React, { useState, useEffect } from 'react';
import { ArrowLeft, Upload, Settings, Users, Folder, BarChart3, FileText, Download, ChevronDown, Image } from 'lucide-react';
import { api } from '../api';
import PatientsTab from './tabs/PatientsTab';
import GroupsTab from './tabs/GroupsTab';
import ParametersTab from './tabs/ParametersTab';
import AnalyticsTab from './tabs/AnalyticsTab';
import FindingsTab from './tabs/FindingsTab';
import GalleryTab from './tabs/GalleryTab';
import PatientDashboard from './PatientDashboard';
import PatientImageUploadModal from './PatientImageUploadModal';

const StudyWorkspace = ({ studyId, onBack, initialTab, hideHeader }) => {
  const [study, setStudy] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState(initialTab || 'patients');
  const [stats, setStats] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [showImageUploadModal, setShowImageUploadModal] = useState(false);
  const [patients, setPatients] = useState([]);
  const [exportOpen, setExportOpen] = useState(false);
  const [selectedPatientId, setSelectedPatientId] = useState(null);

  useEffect(() => {
    if (studyId) {
      fetchStudyData();
      fetchStats();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [studyId]);

  useEffect(() => {
    if (initialTab) {
      setActiveTab(initialTab);
    }
  }, [initialTab]);

  const fetchStudyData = async () => {
    try {
      const response = await api.studies.get(studyId);
      setStudy(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching study:', error);
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await api.studies.stats(studyId);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const fetchPatients = async () => {
    try {
      const response = await fetch(`/api/studies/${studyId}/patients`);
      const data = await response.json();
      setPatients(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error('Error fetching patients:', error);
      setPatients([]);
    }
  };

  const handleOpenImageUpload = async () => {
    await fetchPatients();
    setShowImageUploadModal(true);
  };

  const downloadBlob = (blob, filename) => {
    const link = document.createElement('a');
    const objectUrl = URL.createObjectURL(blob);
    link.href = objectUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(objectUrl);
  };

  const handleExport = async (type) => {
    try {
      if (type === 'excel') {
        const res = await api.studies.export.excel(studyId);
        downloadBlob(res.data, `study_${studyId}.xlsx`);
      } else if (type === 'csv') {
        const res = await api.studies.export.csv(studyId);
        downloadBlob(res.data, `study_${studyId}_patients.csv`);
      } else if (type === 'json') {
        const res = await api.studies.export.json(studyId);
        const file = new Blob([JSON.stringify(res.data, null, 2)], { type: 'application/json' });
        downloadBlob(file, `study_${studyId}.json`);
      }
    } catch (err) {
      alert(`Failed to export: ${err.message}`);
    }
    setExportOpen(false);
  };


  const handleFileUpload = async (e) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    console.log(`📤 Uploading ${files.length} file(s)...`);
    setUploading(true);
    
    for (const file of files) {
      try {
        console.log(`📄 Uploading: ${file.name}`);
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`/api/studies/${studyId}/upload`, {
          method: 'POST',
          body: formData
        });

        console.log(`📡 Response status: ${response.status}`);

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
          throw new Error(errorData.detail || `HTTP ${response.status}`);
        }

        const result = await response.json();
        console.log(`📊 Upload result:`, result);
        
        if (result.success) {
          console.log(`✅ File uploaded successfully: ${file.name}`);
          alert(`✅ Successfully uploaded ${file.name}\n\nPatient: ${result.patient_name || 'Unknown'}\nParameters: ${result.parameter_count || 0}`);
          // Refresh stats
          await fetchStats();
        } else {
          console.error(`❌ Upload failed:`, result.error);
          alert(`❌ Failed to upload ${file.name}\n\nError: ${result.error || 'Unknown error'}`);
        }
      } catch (error) {
        console.error(`❌ Upload error for ${file.name}:`, error);
        alert(`❌ Error uploading ${file.name}\n\nError: ${error.message || 'Unknown error'}`);
      }
    }

    setUploading(false);
    // Clear the input
    e.target.value = '';
  };

  const tabs = [
    { id: 'patients', label: 'Patients', icon: Users },
    { id: 'groups', label: 'Groups', icon: Folder },
    { id: 'parameters', label: 'Parameters', icon: Settings },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
    { id: 'findings', label: 'Findings', icon: FileText },
    { id: 'gallery', label: 'Gallery', icon: Image }
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  if (!study) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-700 mb-2">Study not found</h2>
          <button onClick={onBack} className="text-blue-600 hover:underline">
            Go back
          </button>
        </div>
      </div>
    );
  }

  // If a patient is selected, show patient dashboard
  if (selectedPatientId) {
    return (
      <PatientDashboard 
        studyId={studyId}
        patientId={selectedPatientId}
        onBack={() => setSelectedPatientId(null)}
      />
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      {!hideHeader && (
      <div className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div className="flex items-center gap-3 sm:gap-4">
              <button
                onClick={onBack}
                className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <ArrowLeft className="w-5 h-5 text-gray-600" />
              </button>
              <div>
                <h1 className="text-xl sm:text-2xl font-bold text-gray-900">{study.study_name}</h1>
                {study.disease_type && (
                  <p className="text-sm text-blue-600 font-medium">{study.disease_type}</p>
                )}
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2 sm:gap-3 relative w-full sm:w-auto">
              <button onClick={() => setExportOpen(!exportOpen)} className="flex items-center gap-2 px-3 sm:px-4 py-2 text-gray-700 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors text-sm">
                <Download className="w-4 h-4" />
                <span className="hidden sm:inline">Export</span>
                <ChevronDown className="w-4 h-4" />
              </button>
              {exportOpen && (
                <div className="absolute right-0 top-10 bg-white border border-gray-200 rounded-lg shadow-md z-10 w-44">
                  <button onClick={() => handleExport('excel')} className="w-full text-left px-4 py-2 hover:bg-gray-50">Excel (.xlsx)</button>
                  <button onClick={() => handleExport('csv')} className="w-full text-left px-4 py-2 hover:bg-gray-50">CSV (patients)</button>
                  <button onClick={() => handleExport('json')} className="w-full text-left px-4 py-2 hover:bg-gray-50">JSON</button>
                </div>
              )}
              <button 
                onClick={handleOpenImageUpload}
                className="flex items-center gap-2 px-3 sm:px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors text-sm"
              >
                <Image className="w-4 h-4" />
                <span className="hidden lg:inline">Process Images (AI)</span>
                <span className="lg:hidden">AI Process</span>
              </button>
              <label className="flex items-center gap-2 px-3 sm:px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors cursor-pointer text-sm">
                <Upload className="w-4 h-4" />
                <span className="hidden sm:inline">{uploading ? 'Uploading...' : 'Upload Data'}</span>
                <span className="sm:hidden">{uploading ? '...' : 'Upload'}</span>
                <input
                  type="file"
                  multiple
                  accept=".pdf,.doc,.docx"
                  onChange={handleFileUpload}
                  className="hidden"
                  disabled={uploading}
                />
              </label>
            </div>
          </div>

          {/* Stats Bar */}
          {stats && (
            <div className="mt-4 grid grid-cols-2 md:grid-cols-5 gap-4">
              <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 flex items-center justify-between">
                <div>
                  <p className="text-xs text-gray-500 font-medium uppercase tracking-wide">Patients</p>
                  <p className="text-xl sm:text-2xl font-bold text-gray-900">{stats.patient_count}</p>
                </div>
                <div className="h-9 w-9 rounded-full bg-blue-50 flex items-center justify-center">
                  <Users className="w-4 h-4 text-blue-600" />
                </div>
              </div>
              <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 flex items-center justify-between">
                <div>
                  <p className="text-xs text-gray-500 font-medium uppercase tracking-wide">Groups</p>
                  <p className="text-xl sm:text-2xl font-bold text-gray-900">{stats.group_count}</p>
                </div>
                <div className="h-9 w-9 rounded-full bg-teal-50 flex items-center justify-center">
                  <Folder className="w-4 h-4 text-teal-600" />
                </div>
              </div>
              <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 flex items-center justify-between">
                <div>
                  <p className="text-xs text-gray-500 font-medium uppercase tracking-wide">Parameters</p>
                  <p className="text-xl sm:text-2xl font-bold text-gray-900">{stats.parameter_count}</p>
                </div>
                <div className="h-9 w-9 rounded-full bg-purple-50 flex items-center justify-center">
                  <Settings className="w-4 h-4 text-purple-600" />
                </div>
              </div>
              <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 flex items-center justify-between">
                <div>
                  <p className="text-xs text-gray-500 font-medium uppercase tracking-wide">Files</p>
                  <p className="text-xl sm:text-2xl font-bold text-gray-900">{stats.file_count}</p>
                </div>
                <div className="h-9 w-9 rounded-full bg-orange-50 flex items-center justify-center">
                  <FileText className="w-4 h-4 text-orange-600" />
                </div>
              </div>
              <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 flex items-center justify-between">
                <div>
                  <p className="text-xs text-gray-500 font-medium uppercase tracking-wide">Processed</p>
                  <p className="text-xl sm:text-2xl font-bold text-gray-900">{stats.processed_files}</p>
                </div>
                <div className="h-9 w-9 rounded-full bg-green-50 flex items-center justify-center">
                  <BarChart3 className="w-4 h-4 text-green-600" />
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Tabs */}
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex gap-1 border-b border-gray-200">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center gap-2 px-4 py-3 font-medium transition-colors relative ${
                    activeTab === tab.id
                      ? 'text-blue-600 border-b-2 border-blue-600'
                      : 'text-gray-600 hover:text-gray-900'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {tab.label}
                </button>
              );
            })}
          </div>
        </div>
      </div>
      )}

      {/* Tab Content */}
      <div className="max-w-7xl mx-auto px-6 py-6">
        {activeTab === 'patients' && <PatientsTab studyId={studyId} onPatientClick={setSelectedPatientId} />}
        {activeTab === 'groups' && <GroupsTab studyId={studyId} />}
        {activeTab === 'parameters' && <ParametersTab studyId={studyId} />}
        {activeTab === 'analytics' && <AnalyticsTab studyId={studyId} />}
        {activeTab === 'findings' && <FindingsTab studyId={studyId} />}
        {activeTab === 'gallery' && <GalleryTab studyId={studyId} />}
      </div>

      {/* Patient Image Upload Modal */}
      <PatientImageUploadModal
        isOpen={showImageUploadModal}
        onClose={() => setShowImageUploadModal(false)}
        patients={patients}
        studyId={studyId}
        onSuccess={() => {
          fetchStats();
          setActiveTab('patients');
        }}
      />
    </div>
  );
};

export default StudyWorkspace;
