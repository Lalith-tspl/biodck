import React, { useState } from 'react';
import StudyGallery from './components/StudyGallery';
import StudyWorkspace from './components/StudyWorkspace';
import CreateStudyModal from './components/CreateStudyModal';

const StudyApp = () => {
  const [currentView, setCurrentView] = useState('gallery'); // 'gallery' or 'workspace'
  const [selectedStudyId, setSelectedStudyId] = useState(null);
  const [showCreateModal, setShowCreateModal] = useState(false);

  const handleStudyClick = (studyId) => {
    setSelectedStudyId(studyId);
    setCurrentView('workspace');
  };

  const handleBackToGallery = () => {
    setCurrentView('gallery');
    setSelectedStudyId(null);
  };

  const handleCreateStudy = () => {
    setShowCreateModal(true);
  };

  const handleStudyCreated = (result) => {
    console.log('Study created:', result);
    // Optionally navigate to the new study
    if (result.study_id) {
      setSelectedStudyId(result.study_id);
      setCurrentView('workspace');
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {currentView === 'gallery' ? (
        <StudyGallery
          onStudyClick={handleStudyClick}
          onCreateStudy={handleCreateStudy}
        />
      ) : (
        <StudyWorkspace
          studyId={selectedStudyId}
          onBack={handleBackToGallery}
        />
      )}

      <CreateStudyModal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        onSuccess={handleStudyCreated}
      />
    </div>
  );
};

export default StudyApp;
