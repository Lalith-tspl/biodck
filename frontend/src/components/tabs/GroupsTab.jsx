import React, { useState, useEffect } from 'react';
import { Folder, Plus, X, Users, CheckSquare } from 'lucide-react';
import { api } from '../../api';

const GroupsTab = ({ studyId }) => {
  const [groups, setGroups] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newGroup, setNewGroup] = useState({
    group_name: '',
    description: '',
    color: '#3B82F6'
  });
  const [manageGroupId, setManageGroupId] = useState(null);
  const [patients, setPatients] = useState([]);
  const [selectedPatientIds, setSelectedPatientIds] = useState([]);
  const [adding, setAdding] = useState(false);

  useEffect(() => {
    fetchGroups();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [studyId]);

  const fetchGroups = async () => {
    try {
      const response = await api.studies.groups.list(studyId);
      setGroups(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching groups:', error);
      setLoading(false);
    }
  };

  const fetchPatients = async () => {
    try {
      const response = await api.studies.patients.list(studyId);
      setPatients(response.data);
    } catch (error) {
      console.error('Error fetching patients:', error);
    }
  };

  const handleCreateGroup = async () => {
    if (!newGroup.group_name.trim()) {
      alert('Please enter a group name');
      return;
    }

    try {
      const response = await api.studies.groups.create(studyId, newGroup);
      const result = response.data;
      if (result.success) {
        setShowCreateModal(false);
        setNewGroup({ group_name: '', description: '', color: '#3B82F6' });
        fetchGroups(); // Refresh groups
      } else {
        alert('Failed to create group: ' + result.error);
      }
    } catch (error) {
      console.error('Error creating group:', error);
      alert('Error creating group');
    }
  };

  const openManageGroup = async (groupId) => {
    setManageGroupId(groupId);
    setSelectedPatientIds([]);
    await fetchPatients();
  };

  const toggleSelectPatient = (pid) => {
    setSelectedPatientIds((prev) =>
      prev.includes(pid) ? prev.filter((id) => id !== pid) : [...prev, pid]
    );
  };

  const addSelectedToGroup = async () => {
    if (!manageGroupId || selectedPatientIds.length === 0) {
      alert('Select at least one patient');
      return;
    }
    setAdding(true);
    try {
      const response = await api.studies.groups.addPatients(studyId, manageGroupId, selectedPatientIds);
      const result = response.data;
      if (result && result.success) {
        setManageGroupId(null);
        setSelectedPatientIds([]);
        await fetchGroups();
      } else {
        alert('Failed to add patients');
      }
    } catch (err) {
      alert('Error adding patients to group');
    } finally {
      setAdding(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading groups...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">Patient Groups</h2>
        <button 
          onClick={() => setShowCreateModal(true)}
          className="flex items-center gap-2 px-4 py-2 bg-teal-600 text-white rounded-lg hover:bg-teal-700"
        >
          <Plus className="w-4 h-4" />
          Create Group
        </button>
      </div>

      {groups.length === 0 ? (
        <div className="bg-white rounded-xl shadow-md p-12 text-center">
          <Folder className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-600 mb-2">No groups created</h3>
          <p className="text-gray-500">Create groups to organize and compare patients</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {groups.map((group) => (
            <div key={group.group_id} className="bg-white rounded-xl shadow-md p-6 border-l-4" style={{ borderColor: group.color || '#3B82F6' }}>
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-lg font-bold text-gray-900">{group.group_name}</h3>
                <span className="text-2xl font-bold text-blue-600">{group.patient_count || 0}</span>
              </div>
              {group.description && (
                <p className="text-sm text-gray-600 mb-3">{group.description}</p>
              )}
              <div className="text-xs text-gray-500">
                Created: {new Date(group.created_at).toLocaleDateString()}
              </div>
              <div className="mt-4">
                <button
                  onClick={() => openManageGroup(group.group_id)}
                  className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  <Users className="w-4 h-4" />
                  Manage Members
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Create Group Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-2xl max-w-md w-full p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xl font-bold text-gray-900">Create New Group</h3>
              <button
                onClick={() => setShowCreateModal(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Group Name <span className="text-red-500">*</span>
                </label>
                <input
                  type="text"
                  value={newGroup.group_name}
                  onChange={(e) => setNewGroup({ ...newGroup, group_name: e.target.value })}
                  placeholder="e.g., Partial Thyroidectomy"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Description
                </label>
                <textarea
                  value={newGroup.description}
                  onChange={(e) => setNewGroup({ ...newGroup, description: e.target.value })}
                  placeholder="Describe this group..."
                  rows="3"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-teal-500 focus:border-transparent resize-none"
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  Color
                </label>
                <div className="flex gap-2">
                  {['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'].map((color) => (
                    <button
                      key={color}
                      onClick={() => setNewGroup({ ...newGroup, color })}
                      className={`w-10 h-10 rounded-lg border-2 ${
                        newGroup.color === color ? 'border-gray-900' : 'border-gray-300'
                      }`}
                      style={{ backgroundColor: color }}
                    />
                  ))}
                </div>
              </div>

              <div className="flex gap-3 pt-4">
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  onClick={handleCreateGroup}
                  className="flex-1 px-4 py-2 bg-teal-600 text-white rounded-lg hover:bg-teal-700"
                >
                  Create Group
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {manageGroupId && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-2xl max-w-2xl w-full p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xl font-bold text-gray-900">Add Patients to Group</h3>
              <button onClick={() => setManageGroupId(null)} className="text-gray-400 hover:text-gray-600">
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 mb-3 text-sm text-blue-800 flex items-center gap-2">
              <CheckSquare className="w-4 h-4" />
              Select patients below to add them to this group.
            </div>
            <div className="max-h-[50vh] overflow-y-auto border border-gray-200 rounded-lg">
              <table className="w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-2 text-left text-xs font-semibold text-gray-600 uppercase">Select</th>
                    <th className="px-4 py-2 text-left text-xs font-semibold text-gray-600 uppercase">Name</th>
                    <th className="px-4 py-2 text-left text-xs font-semibold text-gray-600 uppercase">Age</th>
                    <th className="px-4 py-2 text-left text-xs font-semibold text-gray-600 uppercase">Gender</th>
                    <th className="px-4 py-2 text-left text-xs font-semibold text-gray-600 uppercase">Current Group</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {patients.map((p) => (
                    <tr key={p.patient_id}>
                      <td className="px-4 py-2">
                        <input
                          type="checkbox"
                          checked={selectedPatientIds.includes(p.patient_id)}
                          onChange={() => toggleSelectPatient(p.patient_id)}
                          className="w-4 h-4 text-blue-600 rounded focus:ring-2 focus:ring-blue-500"
                        />
                      </td>
                      <td className="px-4 py-2 text-sm text-gray-900">{p.name}</td>
                      <td className="px-4 py-2 text-sm text-gray-600">{p.age}</td>
                      <td className="px-4 py-2 text-sm text-gray-600">{p.gender}</td>
                      <td className="px-4 py-2 text-sm text-gray-600">{p.group_id ? `Group ${p.group_id}` : 'Ungrouped'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="flex gap-3 pt-4">
              <button onClick={() => setManageGroupId(null)} className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50">Cancel</button>
              <button onClick={addSelectedToGroup} disabled={adding} className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50">
                {adding ? 'Adding...' : 'Add Selected'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default GroupsTab;
