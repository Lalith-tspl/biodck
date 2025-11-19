import React, { useState, useEffect } from 'react';
import { Settings, CheckSquare, Square } from 'lucide-react';

const ParametersTab = ({ studyId }) => {
  const [availableParams, setAvailableParams] = useState([]);
  const [selectedParams, setSelectedParams] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchParameters();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [studyId]);

  const fetchParameters = async () => {
    try {
      const [available, selected] = await Promise.all([
        fetch(`/api/studies/${studyId}/available-parameters`).then(r => r.json()),
        fetch(`/api/studies/${studyId}/selected-parameters`).then(r => r.json())
      ]);
      setAvailableParams(available);
      setSelectedParams(selected.map(p => p.normalized_name));
      setLoading(false);
    } catch (error) {
      console.error('Error fetching parameters:', error);
      setLoading(false);
    }
  };

  const toggleParameter = (paramName) => {
    if (selectedParams.includes(paramName)) {
      setSelectedParams(selectedParams.filter(p => p !== paramName));
    } else {
      setSelectedParams([...selectedParams, paramName]);
    }
  };

  const saveSelection = async () => {
    try {
      const params = availableParams
        .filter(p => selectedParams.includes(p.normalized_name))
        .map(p => ({
          parameter_name: p.parameter_name,
          normalized_name: p.normalized_name,
          parameter_type: 'lab_value'
        }));

      await fetch(`/api/studies/${studyId}/select-parameters`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ parameters: params })
      });

      alert('Parameters saved successfully!');
    } catch (error) {
      console.error('Error saving parameters:', error);
      alert('Failed to save parameters');
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading parameters...</div>;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold text-gray-900">Select Parameters</h2>
          <p className="text-sm text-gray-600 mt-1">Choose which lab parameters should be used in analytics and visualizations.</p>
        </div>
        <button
          onClick={saveSelection}
          className="px-6 py-2.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium shadow-sm"
        >
          Save Selection
        </button>
      </div>

      {/* Selection Summary */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-blue-50 border border-blue-100 rounded-lg px-4 py-3">
        <div className="text-sm text-blue-900">
          <span className="font-semibold">Selected:</span>{' '}
          <span className="font-bold">{selectedParams.length}</span>
          <span className="opacity-80"> / {availableParams.length} parameters</span>
        </div>
        {selectedParams.length > 0 && (
          <div className="flex flex-wrap gap-2 max-w-full text-xs">
            {selectedParams.slice(0, 5).map((name) => {
              const param = availableParams.find(p => p.normalized_name === name);
              return (
                <span
                  key={name}
                  className="inline-flex items-center px-2.5 py-1 rounded-full bg-white text-blue-700 border border-blue-100"
                >
                  {param?.parameter_name || name}
                </span>
              );
            })}
            {selectedParams.length > 5 && (
              <span className="text-blue-800">+{selectedParams.length - 5} more</span>
            )}
          </div>
        )}
      </div>

      {availableParams.length === 0 ? (
        <div className="bg-white rounded-xl shadow-md p-12 text-center">
          <Settings className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-600 mb-2">No parameters available</h3>
          <p className="text-gray-500">Upload patient data to extract parameters.</p>
        </div>
      ) : (
        <div className="bg-white rounded-xl shadow-md p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {availableParams.map((param) => {
              const isSelected = selectedParams.includes(param.normalized_name);
              return (
                <div
                  key={param.normalized_name}
                  onClick={() => toggleParameter(param.normalized_name)}
                  className={`group p-4 border-2 rounded-xl cursor-pointer transition-all ${
                    isSelected
                      ? 'border-blue-500 bg-blue-50 shadow-sm'
                      : 'border-gray-200 hover:border-blue-200 hover:bg-blue-50/40'
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <div className="flex-shrink-0 mt-0.5">
                      {isSelected ? (
                        <CheckSquare className="w-5 h-5 text-blue-600" />
                      ) : (
                        <Square className="w-5 h-5 text-gray-400 group-hover:text-blue-500" />
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="font-semibold text-gray-900 truncate">{param.parameter_name}</p>
                      {param.unit && (
                        <p className="text-xs text-gray-500 mt-1">
                          Unit: <span className="font-medium text-gray-700">{param.unit}</span>
                        </p>
                      )}
                      {param.category && (
                        <p className="text-xs text-gray-400 mt-1">{param.category}</p>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default ParametersTab;
