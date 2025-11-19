import React, { useState, useEffect } from 'react';
import { BarChart3, Activity, AlertCircle, Radar, GitBranch, Box, Layers, TrendingUp, Grid3x3, Maximize2 } from 'lucide-react';

const AnalyticsTab = ({ studyId }) => {
  const [parameters, setParameters] = useState([]);
  const [selectedParams, setSelectedParams] = useState([]);
  const [correlationResults, setCorrelationResults] = useState(null);
  const [groupComparison, setGroupComparison] = useState(null);
  const [loading, setLoading] = useState(false);
  const [groups, setGroups] = useState([]);
  const [advancedViz, setAdvancedViz] = useState(null);
  const [vizType, setVizType] = useState(null);

  useEffect(() => {
    fetchParameters();
    fetchGroups();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [studyId]);

  const fetchParameters = async () => {
    try {
      const selectedRes = await fetch(`/api/studies/${studyId}/selected-parameters`);
      const selected = await selectedRes.json();
      setParameters(selected);
      if (selected.length > 0) {
        setSelectedParams(selected.slice(0, Math.min(3, selected.length)).map(p => p.normalized_name));
      } else {
        const availRes = await fetch(`/api/studies/${studyId}/available-parameters`);
        const avail = await availRes.json();
        if (avail.length > 0) {
          const first = avail.slice(0, Math.min(4, avail.length)).map(p => p.normalized_name);
          setSelectedParams(first);
          setParameters(avail.map(p => ({ parameter_name: p.parameter_name, normalized_name: p.normalized_name })));
        }
      }
    } catch (error) {
      console.error('Error fetching parameters:', error);
    }
  };

  const fetchGroups = async () => {
    try {
      const response = await fetch(`/api/studies/${studyId}/groups`);
      const data = await response.json();
      setGroups(data);
    } catch (error) {
      console.error('Error fetching groups:', error);
    }
  };

  const runCorrelationAnalysis = async () => {
    if (selectedParams.length < 2) {
      alert('Please select at least 2 parameters for correlation analysis');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`/api/studies/${studyId}/analytics/correlation`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          parameters: selectedParams,
          method: 'pearson'
        })
      });
      const data = await response.json();
      setCorrelationResults(data);
    } catch (error) {
      console.error('Error running correlation analysis:', error);
    } finally {
      setLoading(false);
    }
  };

  const runGroupComparison = async () => {
    if (groups.length < 1) {
      alert('Create at least one group to compare against rest');
      return;
    }

    if (selectedParams.length === 0) {
      alert('Please select parameters to compare');
      return;
    }

    setLoading(true);
    try {
      const groupIds = groups.map(g => g.group_id);
      const response = await fetch(`/api/studies/${studyId}/analytics/group-comparison`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          group_ids: groupIds,
          parameters: selectedParams,
          test_type: 'auto'
        })
      });
      const data = await response.json();
      setGroupComparison(data);
    } catch (error) {
      console.error('Error running group comparison:', error);
    } finally {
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

  const runAdvancedVisualization = async (type) => {
    if (selectedParams.length < 2) {
      alert('Please select at least 2 parameters for visualization');
      return;
    }

    setLoading(true);
    setVizType(type);
    try {
      const response = await fetch(`/api/studies/${studyId}/analytics/advanced-viz`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          viz_type: type,
          parameters: selectedParams,
          group_ids: groups.map(g => g.group_id)
        })
      });
      const data = await response.json();
      setAdvancedViz(data);
    } catch (error) {
      console.error('Error running advanced visualization:', error);
      alert('Visualization not yet implemented on backend. Coming soon!');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-teal-600 rounded-2xl p-6 text-white shadow-md">
        <div className="flex items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-semibold mb-1">Analytics Dashboard</h2>
            <p className="text-blue-100 text-sm">Run statistical analysis and discover relationships between your study parameters.</p>
          </div>
          <div className="hidden md:flex items-center gap-4 text-xs text-blue-100">
            <div className="px-3 py-2 rounded-lg bg-white/10 border border-white/20">
              <div className="uppercase tracking-wide">Selected Parameters</div>
              <div className="text-lg font-semibold">{selectedParams.length}</div>
            </div>
            <div className="px-3 py-2 rounded-lg bg-white/10 border border-white/20">
              <div className="uppercase tracking-wide">Sample Size</div>
              <div className="text-lg font-semibold">{correlationResults?.sample_size || 0}</div>
            </div>
          </div>
        </div>
      </div>

      {/* Parameter Selection */}
      <div className="bg-white rounded-xl shadow-md p-6">
        <h3 className="text-lg font-bold text-gray-900 mb-4">Select Parameters for Analysis</h3>
        {parameters.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <AlertCircle className="w-12 h-12 mx-auto mb-3 text-gray-300" />
            <p>No parameters selected. Go to Parameters tab to select parameters first.</p>
          </div>
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
            {parameters.map((param) => (
              <label
                key={param.normalized_name}
                className="flex items-center gap-2 p-3 border border-gray-200 rounded-lg hover:bg-blue-50 cursor-pointer transition-colors"
              >
                <input
                  type="checkbox"
                  checked={selectedParams.includes(param.normalized_name)}
                  onChange={() => toggleParameter(param.normalized_name)}
                  className="w-4 h-4 text-blue-600 rounded focus:ring-2 focus:ring-blue-500"
                />
                <span className="text-sm font-medium text-gray-700">{param.parameter_name}</span>
              </label>
            ))}
          </div>
        )}
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 text-sm text-gray-600">
          <div>
            Selected: <span className="font-medium">{selectedParams.length}</span> parameter{selectedParams.length !== 1 ? 's' : ''}
          </div>
          {selectedParams.length > 0 && (
            <div className="flex flex-wrap gap-2 max-w-full">
              {selectedParams.map((p) => (
                <span
                  key={p}
                  className="inline-flex items-center px-2.5 py-1 rounded-full bg-blue-50 text-blue-700 text-xs font-medium border border-blue-100"
                >
                  {p}
                </span>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Analysis Actions */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Correlation Analysis */}
        <div className="bg-white rounded-xl shadow-md p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-blue-100 rounded-lg">
              <Activity className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-gray-900">Correlation Analysis</h3>
              <p className="text-sm text-gray-600">Find relationships between parameters</p>
            </div>
          </div>
          <button
            onClick={runCorrelationAnalysis}
            disabled={loading || selectedParams.length < 2}
            className="w-full py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
          >
            {loading ? 'Running...' : 'Run Correlation Analysis'}
          </button>
        </div>

        {/* Group Comparison */}
        <div className="bg-white rounded-xl shadow-md p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-3 bg-teal-100 rounded-lg">
              <BarChart3 className="w-6 h-6 text-teal-600" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-gray-900">Group Comparison</h3>
              <p className="text-sm text-gray-600">Compare parameters across groups</p>
            </div>
          </div>
          <button
            onClick={runGroupComparison}
            disabled={loading || groups.length < 1 || selectedParams.length === 0}
            className="w-full py-3 bg-teal-600 text-white rounded-lg hover:bg-teal-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
          >
            {loading ? 'Running...' : 'Compare Groups'}
          </button>
          {groups.length < 1 && (
            <p className="text-xs text-orange-600 mt-2">Create at least 1 group (compares against rest)</p>
          )}
        </div>
      </div>

      {/* Advanced Visualizations Section */}
      <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl p-6 border border-purple-200">
        <div className="mb-6">
          <h3 className="text-2xl font-bold text-gray-900 mb-2 flex items-center gap-2">
            <Layers className="w-6 h-6 text-purple-600" />
            Advanced Visualizations
          </h3>
          <p className="text-sm text-gray-600">Multi-parameter analysis and patient comparison tools</p>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          {/* Scatter Plot Matrix */}
          <button
            onClick={() => runAdvancedVisualization('scatter_matrix')}
            disabled={loading || selectedParams.length < 2}
            className="bg-white p-6 rounded-xl border-2 border-gray-200 hover:border-blue-500 hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed text-left group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-3 bg-blue-100 rounded-lg group-hover:bg-blue-200 transition-colors">
                <Grid3x3 className="w-6 h-6 text-blue-600" />
              </div>
              <div className="flex-1">
                <h4 className="font-bold text-gray-900">Scatter Plot Matrix</h4>
              </div>
            </div>
            <p className="text-xs text-gray-600 leading-relaxed">
              Compare multiple parameters simultaneously. Shows relationships across all variable combinations.
            </p>
          </button>

          {/* Parallel Coordinates */}
          <button
            onClick={() => runAdvancedVisualization('parallel_coordinates')}
            disabled={loading || selectedParams.length < 3}
            className="bg-white p-6 rounded-xl border-2 border-gray-200 hover:border-purple-500 hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed text-left group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-3 bg-purple-100 rounded-lg group-hover:bg-purple-200 transition-colors">
                <GitBranch className="w-6 h-6 text-purple-600" />
              </div>
              <div className="flex-1">
                <h4 className="font-bold text-gray-900">Parallel Coordinates</h4>
              </div>
            </div>
            <p className="text-xs text-gray-600 leading-relaxed">
              Visualize patient profiles across 20+ parameters. Each line represents one patient.
            </p>
          </button>

          {/* Radar Chart */}
          <button
            onClick={() => runAdvancedVisualization('radar_chart')}
            disabled={loading || selectedParams.length < 3}
            className="bg-white p-6 rounded-xl border-2 border-gray-200 hover:border-green-500 hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed text-left group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-3 bg-green-100 rounded-lg group-hover:bg-green-200 transition-colors">
                <Radar className="w-6 h-6 text-green-600" />
              </div>
              <div className="flex-1">
                <h4 className="font-bold text-gray-900">Radar Chart</h4>
              </div>
            </div>
            <p className="text-xs text-gray-600 leading-relaxed">
              Compare patients across 6-10 key parameters in circular layout. Easy visual comparison.
            </p>
          </button>

          {/* Heat Map */}
          <button
            onClick={() => runAdvancedVisualization('heatmap')}
            disabled={loading || selectedParams.length < 2}
            className="bg-white p-6 rounded-xl border-2 border-gray-200 hover:border-orange-500 hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed text-left group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-3 bg-orange-100 rounded-lg group-hover:bg-orange-200 transition-colors">
                <Layers className="w-6 h-6 text-orange-600" />
              </div>
              <div className="flex-1">
                <h4 className="font-bold text-gray-900">Patient Heat Map</h4>
              </div>
            </div>
            <p className="text-xs text-gray-600 leading-relaxed">
              Color-coded grid showing parameter values. Quick identification of abnormalities.
            </p>
          </button>

          {/* Box Plot */}
          <button
            onClick={() => runAdvancedVisualization('box_plot')}
            disabled={loading || selectedParams.length < 1}
            className="bg-white p-6 rounded-xl border-2 border-gray-200 hover:border-teal-500 hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed text-left group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-3 bg-teal-100 rounded-lg group-hover:bg-teal-200 transition-colors">
                <Box className="w-6 h-6 text-teal-600" />
              </div>
              <div className="flex-1">
                <h4 className="font-bold text-gray-900">Box Plot</h4>
              </div>
            </div>
            <p className="text-xs text-gray-600 leading-relaxed">
              Statistical distribution comparison. Shows median, quartiles, and outliers.
            </p>
          </button>

          {/* PCA Plot */}
          <button
            onClick={() => runAdvancedVisualization('pca')}
            disabled={loading || selectedParams.length < 3}
            className="bg-white p-6 rounded-xl border-2 border-gray-200 hover:border-indigo-500 hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed text-left group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-3 bg-indigo-100 rounded-lg group-hover:bg-indigo-200 transition-colors">
                <TrendingUp className="w-6 h-6 text-indigo-600" />
              </div>
              <div className="flex-1">
                <h4 className="font-bold text-gray-900">PCA Plot</h4>
              </div>
            </div>
            <p className="text-xs text-gray-600 leading-relaxed">
              2D/3D visualization of high-dimensional data. Identify patient subgroups and clusters.
            </p>
          </button>
        </div>

        {/* Visualization Result */}
        {advancedViz && vizType && (
          <div className="mt-6 bg-white rounded-xl p-6 border border-gray-200">
            <h4 className="text-lg font-bold text-gray-900 mb-4 capitalize">
              {vizType.replace('_', ' ')} Visualization
            </h4>
            {advancedViz.image ? (
              <img
                src={advancedViz.image}
                alt={vizType}
                className="w-full max-w-4xl mx-auto rounded-lg shadow-lg border border-gray-100"
              />
            ) : (
              <div className="text-center py-12 text-gray-500">
                <AlertCircle className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                <p>Visualization generation in progress or not available yet.</p>
                <p className="text-sm mt-2">Backend implementation coming soon!</p>
              </div>
            )}
            {advancedViz.description && (
              <p className="mt-4 text-sm text-gray-600">{advancedViz.description}</p>
            )}
          </div>
        )}
      </div>

      {/* Correlation Results */}
      {correlationResults && (
        <div className="bg-white rounded-xl shadow-md p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="text-xl font-semibold text-gray-900">Correlation Results</h3>
              <p className="text-xs text-gray-500 mt-1">
                Correlations are shown for parameter pairs with at least 2 overlapping measurements.
              </p>
            </div>
            <div className="flex gap-3 text-xs">
              <div className="px-3 py-2 rounded-lg bg-gray-50 border border-gray-200">
                <div className="uppercase tracking-wide text-gray-500">Sample Size</div>
                <div className="text-lg font-semibold text-gray-900">{correlationResults.sample_size || 0}</div>
              </div>
              <div className="px-3 py-2 rounded-lg bg-gray-50 border border-gray-200">
                <div className="uppercase tracking-wide text-gray-500">Significant Pairs</div>
                <div className="text-lg font-semibold text-gray-900">{correlationResults.significant_correlations?.length || 0}</div>
              </div>
            </div>
          </div>

          {/* Low sample size warning */}
          {(correlationResults.sample_size || 0) < 3 && (
            <div className="flex items-start gap-2 p-3 rounded-lg bg-amber-50 border border-amber-200 text-sm text-amber-800">
              <AlertCircle className="w-4 h-4 mt-0.5" />
              <div>
                Correlations are based on very few overlapping data points. Add more tests or select parameters with more measurements
                for more reliable results.
              </div>
            </div>
          )}

          {/* Heatmap */}
          {correlationResults.heatmap_image ? (
            <div className="mb-2">
              <img
                src={correlationResults.heatmap_image}
                alt="Correlation Heatmap"
                className="w-full max-w-2xl mx-auto rounded-lg shadow-lg border border-gray-100"
              />
              <div className="mt-3 space-y-1">
                <div className="text-xs text-gray-500 text-center">
                  Red = positive correlation, blue = negative correlation. Values range from -1 to +1.
                </div>
                {(correlationResults.sample_size || 0) < 5 && (
                  <div className="text-xs text-amber-600 text-center font-medium">
                    ⚠️ Gray cells (0 values) indicate insufficient overlapping data between those parameters. Upload more patient tests to see meaningful correlations.
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="text-center py-6 text-gray-500 text-sm border border-dashed border-gray-200 rounded-lg bg-gray-50">
              No heatmap available (insufficient data to compute correlations).
            </div>
          )}

          {/* Significant Correlations */}
          {correlationResults.significant_correlations && correlationResults.significant_correlations.length > 0 && (
            <div className="pt-2 border-t border-gray-100">
              <h4 className="font-semibold text-gray-900 mb-3">Significant Correlations (p &lt; 0.05, |r| &gt; 0.3)</h4>
              <div className="space-y-3">
                {correlationResults.significant_correlations.map((corr, idx) => (
                  <div key={idx} className="p-4 bg-blue-50 rounded-lg border border-blue-200">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-semibold text-gray-900">
                        {corr.param1} 
                        <span className="mx-1 text-gray-400">↔</span>
                        {corr.param2}
                      </span>
                      <span
                        className={`px-3 py-1 rounded-full text-sm font-semibold ${
                          corr.direction === 'positive'
                            ? 'bg-green-100 text-green-800'
                            : 'bg-red-100 text-red-800'
                        }`}
                      >
                        r = {corr.correlation}
                      </span>
                    </div>
                    <div className="text-sm text-gray-600">
                      <span className="font-medium capitalize">{corr.strength}</span> {corr.direction} correlation
                      <span className="ml-2 text-gray-500">(p = {corr.p_value})</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {correlationResults.significant_correlations && correlationResults.significant_correlations.length === 0 && (
            <div className="text-center py-6 text-gray-500 text-sm border-t border-gray-100">
              No significant correlations found for the selected parameters.
            </div>
          )}
        </div>
      )}

      {/* Group Comparison Results */}
      {groupComparison && (
        <div className="bg-white rounded-xl shadow-md p-6">
          <h3 className="text-xl font-bold text-gray-900 mb-4">Group Comparison Results</h3>
          
          {groupComparison.parameters && Object.keys(groupComparison.parameters).map((param) => {
            const paramData = groupComparison.parameters[param];
            return (
              <div key={param} className="mb-6 p-4 bg-gray-50 rounded-lg">
                <h4 className="font-bold text-gray-900 mb-3">{paramData.parameter}</h4>
                
                {/* Group Statistics */}
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 mb-4">
                  {Object.entries(paramData.group_statistics).map(([groupName, stats]) => (
                    <div key={groupName} className="bg-white p-3 rounded-lg border border-gray-200">
                      <p className="text-sm font-semibold text-gray-700 mb-2">{groupName}</p>
                      <p className="text-2xl font-bold text-blue-600">{stats.mean}</p>
                      <p className="text-xs text-gray-500">Mean (n={stats.count})</p>
                      <p className="text-xs text-gray-500 mt-1">SD: {stats.std}</p>
                    </div>
                  ))}
                </div>

                {/* Statistical Test */}
                {paramData.test_results && (
                  <div className={`p-3 rounded-lg ${
                    paramData.test_results.significant ? 'bg-green-50 border border-green-200' : 'bg-gray-100 border border-gray-200'
                  }`}>
                    <div className="flex items-center justify-between">
                      <span className="font-medium text-gray-900">
                        {paramData.test_results.test_type}: {paramData.test_results.statistic}
                      </span>
                      <span className={`px-3 py-1 rounded-full text-sm font-bold ${
                        paramData.test_results.significant ? 'bg-green-100 text-green-800' : 'bg-gray-200 text-gray-700'
                      }`}>
                        p = {paramData.test_results.p_value}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 mt-2">{paramData.test_results.interpretation}</p>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default AnalyticsTab;
