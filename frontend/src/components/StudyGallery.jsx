import React, { useState, useEffect } from 'react';
import { Plus, Search, Calendar, Users, Folder, TrendingUp, CheckCircle, Clock, Archive } from 'lucide-react';
import { api } from '../api';

const StudyGallery = ({ onStudyClick, onCreateStudy }) => {
  const [studies, setStudies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');
  const [sortBy, setSortBy] = useState('recent');

  useEffect(() => {
    fetchStudies();
  }, []);

  const fetchStudies = async () => {
    try {
      console.log('🔍 Fetching studies from API...');
      const response = await api.studies.list();
      console.log('✅ Studies loaded:', response.data);
      setStudies(response.data);
      setLoading(false);
    } catch (error) {
      console.error('❌ Error fetching studies:', error);
      alert('Failed to load studies. Please check your connection.');
      setLoading(false);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'active':
        return <Clock className="w-5 h-5 text-blue-500" />;
      case 'archived':
        return <Archive className="w-5 h-5 text-gray-500" />;
      default:
        return <Folder className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800';
      case 'active':
        return 'bg-blue-100 text-blue-800';
      case 'archived':
        return 'bg-gray-100 text-gray-800';
      default:
        return 'bg-gray-100 text-gray-600';
    }
  };

  const filteredStudies = studies
    .filter(study => {
      const matchesSearch = study.study_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                          (study.disease_type && study.disease_type.toLowerCase().includes(searchTerm.toLowerCase()));
      const matchesFilter = filterStatus === 'all' || study.status === filterStatus;
      return matchesSearch && matchesFilter;
    })
    .sort((a, b) => {
      if (sortBy === 'recent') {
        return new Date(b.created_at) - new Date(a.created_at);
      } else if (sortBy === 'name') {
        return a.study_name.localeCompare(b.study_name);
      } else if (sortBy === 'patients') {
        return (b.patient_count || 0) - (a.patient_count || 0);
      }
      return 0;
    });

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-semibold text-gray-900">Case Studies</h1>
              <p className="text-sm text-gray-600 mt-1">Manage and analyze your medical research studies</p>
            </div>
            <button
              onClick={onCreateStudy}
              className="flex items-center gap-2 bg-blue-600 text-white px-6 py-2.5 rounded-lg hover:bg-blue-700 transition-colors shadow-sm font-medium"
            >
              <Plus className="w-5 h-5" />
              New Study
            </button>
          </div>

          {/* Search and Filters */}
          <div className="mt-6 flex flex-col sm:flex-row gap-4">
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Search by name or disease type..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
            
            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              className="px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white"
            >
              <option value="all">All Status</option>
              <option value="active">Active</option>
              <option value="completed">Completed</option>
              <option value="archived">Archived</option>
            </select>

            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white"
            >
              <option value="recent">Most Recent</option>
              <option value="name">Name (A-Z)</option>
              <option value="patients">Most Patients</option>
            </select>
          </div>
        </div>
      </div>

      {/* Study Cards Grid */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {filteredStudies.length === 0 ? (
          <div className="text-center py-16">
            <Folder className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-gray-600 mb-2">No studies found</h3>
            <p className="text-gray-500 mb-6">Create your first case study to get started</p>
            <button
              onClick={onCreateStudy}
              className="inline-flex items-center gap-2 bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors"
            >
              <Plus className="w-5 h-5" />
              Create Study
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredStudies.map((study) => (
              <div
                key={study.study_id}
                onClick={() => onStudyClick(study.study_id)}
                className="bg-white rounded-xl shadow-sm hover:shadow-md transition-all cursor-pointer border border-gray-200 hover:border-blue-400"
              >
                {/* Card Header */}
                <div className="p-6 border-b border-gray-100">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-2">
                      {getStatusIcon(study.status)}
                      <span className={`text-xs font-semibold px-2 py-1 rounded-full ${getStatusColor(study.status)}`}>
                        {study.status || 'Active'}
                      </span>
                    </div>
                    {study.tags && study.tags.length > 0 && (
                      <div className="flex gap-1">
                        {study.tags.slice(0, 2).map((tag, idx) => (
                          <span key={idx} className="text-xs bg-blue-50 text-blue-600 px-2 py-1 rounded">
                            {tag}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                  
                  <h3 className="text-xl font-bold text-gray-900 mb-2 line-clamp-2">
                    {study.study_name}
                  </h3>
                  
                  {study.disease_type && (
                    <p className="text-sm text-blue-600 font-medium mb-2">
                      {study.disease_type}
                    </p>
                  )}
                  
                  {study.description && (
                    <p className="text-sm text-gray-600 line-clamp-2">
                      {study.description}
                    </p>
                  )}
                </div>

                {/* Card Stats */}
                <div className="p-6 bg-gray-50/50">
                  <div className="grid grid-cols-3 gap-4">
                    <div className="text-center">
                      <div className="flex items-center justify-center mb-1.5">
                        <div className="h-7 w-7 rounded-full bg-blue-50 flex items-center justify-center">
                          <Users className="w-3.5 h-3.5 text-blue-600" />
                        </div>
                      </div>
                      <p className="text-xl font-bold text-gray-900">{study.patient_count || 0}</p>
                      <p className="text-xs text-gray-500 font-medium">Patients</p>
                    </div>
                    
                    <div className="text-center border-l border-r border-gray-200">
                      <div className="flex items-center justify-center mb-1.5">
                        <div className="h-7 w-7 rounded-full bg-teal-50 flex items-center justify-center">
                          <Folder className="w-3.5 h-3.5 text-teal-600" />
                        </div>
                      </div>
                      <p className="text-xl font-bold text-gray-900">{study.group_count || 0}</p>
                      <p className="text-xs text-gray-500 font-medium">Groups</p>
                    </div>
                    
                    <div className="text-center">
                      <div className="flex items-center justify-center mb-1.5">
                        <div className="h-7 w-7 rounded-full bg-purple-50 flex items-center justify-center">
                          <TrendingUp className="w-3.5 h-3.5 text-purple-600" />
                        </div>
                      </div>
                      <p className="text-xl font-bold text-gray-900">
                        {study.status === 'completed' ? '✓' : '-'}
                      </p>
                      <p className="text-xs text-gray-500 font-medium">Analytics</p>
                    </div>
                  </div>

                  {/* Date */}
                  <div className="mt-4 pt-4 border-t border-gray-200 flex items-center justify-between text-xs text-gray-500">
                    <div className="flex items-center gap-1">
                      <Calendar className="w-3 h-3" />
                      <span>{new Date(study.created_at).toLocaleDateString()}</span>
                    </div>
                    {study.hospital && (
                      <span className="truncate max-w-[120px]">{study.hospital}</span>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default StudyGallery;
