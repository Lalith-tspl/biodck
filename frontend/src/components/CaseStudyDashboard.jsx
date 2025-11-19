import React, { useState, useEffect } from 'react';
import { Search, Bell, Maximize2, MoreVertical, TrendingUp, FileText, FolderOpen, Download, Upload, UserPlus, BarChart3, Settings, FileBarChart, Users, Activity, FlaskConical, Image, Plus } from 'lucide-react';
import StudyWorkspace from './StudyWorkspace';
import CreateStudyModal from './CreateStudyModal';
import { api } from '../api';

const CaseStudyDashboard = () => {
  const [currentView, setCurrentView] = useState('dashboard');
  const [activeTab, setActiveTab] = useState('patients');
  const [studies, setStudies] = useState([]);
  const [selectedStudy, setSelectedStudy] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [stats, setStats] = useState({
    totalPatients: 0,
    activeStudies: 0,
    totalTests: 0,
    completedStudies: 0,
    correlations: 0
  });

  useEffect(() => {
    fetchStudiesData();
  }, []);

  const fetchStudiesData = async () => {
    try {
      const response = await api.studies.list();
      const data = response.data;
      setStudies(data);
      
      const totalPatients = data.reduce((sum, s) => sum + (s.patient_count || 0), 0);
      const activeStudies = data.filter(s => s.status === 'active').length;
      const totalTests = data.reduce((sum, s) => sum + (s.processed_files || 0), 0);
      const completedStudies = data.filter(s => s.status === 'completed').length;
      const correlations = data.reduce((sum, s) => sum + (s.parameter_count || 0), 0);

      setStats({ totalPatients, activeStudies, totalTests, completedStudies, correlations });
      
      if (data.length > 0) {
        setSelectedStudy(data[0]);
      }
      setLoading(false);
    } catch (error) {
      console.error('Error fetching studies:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-50">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  const totalStats = {
    patients: stats.totalPatients,
    female: '45%',
    male: '52%',
    other: '3%'
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {currentView === 'dashboard' ? (
        <>
          <div className="bg-white border-b border-gray-200 px-4 sm:px-6 md:px-8 py-4">
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
              <h1 className="text-xl sm:text-2xl font-bold text-gray-900">Analytics</h1>
              <div className="flex flex-wrap items-center gap-2 sm:gap-3">
                <div className="hidden md:flex items-center gap-2 px-4 py-2 bg-gray-50 rounded-lg border border-gray-200">
                  <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                  <span className="text-sm text-gray-700">Medical Research Portal</span>
                </div>
                <button 
                  onClick={() => setShowCreateModal(true)} 
                  className="flex items-center gap-2 px-3 sm:px-4 py-2 bg-blue-600 text-white rounded-lg text-xs sm:text-sm font-medium hover:bg-blue-700 transition-colors"
                >
                  <Plus className="w-4 h-4" />
                  <span className="hidden sm:inline">Create Study</span>
                  <span className="sm:hidden">Create</span>
                </button>
                <button 
                  onClick={() => setCurrentView('study')} 
                  className="px-4 py-2 bg-gray-900 text-white rounded-lg text-sm font-medium hover:bg-gray-800 transition-colors"
                >
                  View Studies
                </button>
              </div>
            </div>
          </div>

          <div className="p-4 sm:p-6 md:p-8">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6 mb-6">
              <div className="bg-gradient-to-br from-orange-400 via-pink-400 to-pink-500 rounded-3xl p-6 text-white shadow-xl">
                <div className="flex items-center justify-between mb-4">
                  <span className="text-sm font-medium opacity-90">Total Patients</span>
                  <MoreVertical size={18} />
                </div>
                <div className="text-3xl sm:text-4xl font-bold mb-6">{stats.totalPatients}</div>
                <div className="grid grid-cols-3 gap-2 sm:gap-4">
                  <div>
                    <div className="text-xs opacity-75 mb-1">Female</div>
                    <div className="text-xl font-bold">{totalStats.female}</div>
                  </div>
                  <div>
                    <div className="text-xs opacity-75 mb-1">Male</div>
                    <div className="text-xl font-bold">{totalStats.male}</div>
                  </div>
                  <div>
                    <div className="text-xs opacity-75 mb-1">Other</div>
                    <div className="text-xl font-bold">{totalStats.other}</div>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-3xl p-6 shadow-sm border border-gray-100">
                <div className="flex items-center justify-between mb-4">
                  <span className="text-sm font-medium text-gray-600">Active Studies</span>
                  <MoreVertical size={18} className="text-gray-400" />
                </div>
                <div className="text-3xl sm:text-4xl font-bold text-gray-900 mt-4">{stats.activeStudies}</div>
                <div className="text-sm text-gray-500 mt-2">Currently running</div>
              </div>

              <div className="bg-pink-50 rounded-3xl p-6 border border-pink-100">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 bg-pink-200 rounded-2xl flex items-center justify-center">
                    <FileText className="text-pink-600" size={24} />
                  </div>
                  <div>
                    <div className="text-2xl sm:text-3xl font-bold text-gray-900">{stats.completedStudies}</div>
                    <div className="text-sm text-gray-600">Completed Studies</div>
                  </div>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-6">
              <div className="bg-white rounded-3xl p-6 shadow-sm border border-gray-100">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-bold text-gray-900">Recent Studies</h3>
                  <button
                    onClick={() => setShowCreateModal(true)}
                    className="flex items-center gap-1 px-3 py-1.5 bg-blue-600 text-white rounded-lg text-xs font-medium hover:bg-blue-700 transition-colors"
                  >
                    <Plus className="w-3 h-3" />
                    New
                  </button>
                </div>
                <div className="space-y-3">
                  {studies.length === 0 ? (
                    <div className="text-center py-8 text-gray-500">
                      <p className="mb-3">No studies yet</p>
                      <button
                        onClick={() => setShowCreateModal(true)}
                        className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors"
                      >
                        <Plus className="w-4 h-4" />
                        Create Your First Study
                      </button>
                    </div>
                  ) : (
                    studies.slice(0, 5).map((study) => (
                    <div 
                      key={study.study_id}
                      onClick={() => {
                        setSelectedStudy(study);
                        setCurrentView('study');
                      }}
                      className="p-4 hover:bg-gray-50 rounded-lg cursor-pointer transition-colors border border-gray-100"
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <h4 className="font-semibold text-gray-900">{study.study_name}</h4>
                          <p className="text-sm text-gray-500">{study.disease_type}</p>
                        </div>
                        <div className="text-right">
                          <div className="text-lg font-bold text-gray-900">{study.patient_count || 0}</div>
                          <div className="text-xs text-gray-500">patients</div>
                        </div>
                      </div>
                    </div>
                  )))}
                </div>
              </div>

              <div className="bg-white rounded-3xl p-6 shadow-sm border border-gray-100">
                <h3 className="text-lg font-bold text-gray-900 mb-4">Quick Stats</h3>
                <div className="space-y-4">
                  <div className="flex items-center justify-between p-3 bg-blue-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <Users className="text-blue-600" size={20} />
                      <span className="text-sm font-medium text-gray-700">Total Patients</span>
                    </div>
                    <span className="text-lg font-bold text-gray-900">{stats.totalPatients}</span>
                  </div>
                  <div className="flex items-center justify-between p-3 bg-green-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <Activity className="text-green-600" size={20} />
                      <span className="text-sm font-medium text-gray-700">Test Results</span>
                    </div>
                    <span className="text-lg font-bold text-gray-900">{stats.totalTests}</span>
                  </div>
                  <div className="flex items-center justify-between p-3 bg-purple-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <BarChart3 className="text-purple-600" size={20} />
                      <span className="text-sm font-medium text-gray-700">Parameters</span>
                    </div>
                    <span className="text-lg font-bold text-gray-900">{stats.correlations}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </>
      ) : (
        selectedStudy && (
          <StudyWorkspace 
            studyId={selectedStudy.study_id}
            onBack={() => setCurrentView('dashboard')}
            hideHeader={false}
          />
        )
      )}

      {/* Create Study Modal */}
      <CreateStudyModal 
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        onSuccess={(newStudy) => {
          setShowCreateModal(false);
          fetchStudiesData();
          setSelectedStudy(newStudy);
          setCurrentView('study');
        }}
      />
    </div>
  );
};

export default CaseStudyDashboard;
