import React, { useState, useEffect } from 'react';
import { FileText, Sparkles, Download } from 'lucide-react';

const FindingsTab = ({ studyId }) => {
  const [findings, setFindings] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchFindings();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [studyId]);

  const fetchFindings = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`/api/studies/${studyId}/findings`);
      if (!response.ok) {
        if (response.status === 500) {
          // Server error - show empty state instead of error
          setFindings({ findings: [], latest_insight: null });
          setLoading(false);
          return;
        }
        throw new Error(`HTTP ${response.status}`);
      }
      const data = await response.json();
      setFindings(data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching findings:', error);
      // Set empty findings instead of showing error
      setFindings({ findings: [], latest_insight: null });
      setLoading(false);
    }
  };

  const generateFindings = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`/api/studies/${studyId}/findings`);
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const data = await response.json();
      setFindings(data);
      setLoading(false);
    } catch (error) {
      console.error('Error generating findings:', error);
      setError(error.message);
      setLoading(false);
    }
  };

  const exportFindingsPdf = () => {
    if (!findings) {
      alert('No findings to export');
      return;
    }
    const win = window.open('', 'printWindow');
    const latest = findings.latest_insight || '';
    const items = (findings.findings || []).map(f => `
      <div style="margin-bottom:16px;border:1px solid #e5e7eb;border-radius:8px;padding:12px;">
        <div style="display:flex;justify-content:space-between;">
          <strong>${f.title || 'Insight'}</strong>
          <span style="font-size:12px;color:#6b7280;">${new Date(f.generated_at).toLocaleString()}</span>
        </div>
        <div style="white-space:pre-wrap;color:#374151;margin-top:8px;">${f.content || ''}</div>
        ${f.confidence !== undefined ? `<div style="margin-top:8px;font-size:12px;color:#6b7280;">Confidence: ${(f.confidence*100).toFixed(0)}%</div>` : ''}
      </div>
    `).join('');
    const html = `
      <html>
        <head>
          <title>Study Findings</title>
          <meta charset="utf-8" />
          <style>
            body { font-family: Arial, sans-serif; padding: 24px; }
            h1 { font-size: 20px; margin-bottom: 12px; }
            .latest { background: #f5f3ff; border: 1px solid #e9d5ff; padding: 12px; border-radius: 8px; margin-bottom: 16px; }
          </style>
        </head>
        <body>
          <h1>Study Findings</h1>
          ${latest ? `<div class="latest"><strong>AI-Generated Insights</strong><div style="white-space:pre-wrap;color:#374151;margin-top:8px;">${latest}</div></div>` : ''}
          ${items}
        </body>
      </html>`;
    win.document.write(html);
    win.document.close();
    win.focus();
    win.print();
    win.close();
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold text-gray-900">Study Findings</h2>
          <p className="text-sm text-gray-600 mt-1">AI-generated insights and clinical summary</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={generateFindings}
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50"
          >
            <Sparkles className="w-4 h-4" />
            {loading ? 'Generating...' : 'Generate Insights'}
          </button>
          <button onClick={exportFindingsPdf} className="flex items-center gap-2 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50">
            <Download className="w-4 h-4" />
            Export PDF
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-4">
          <div className="flex items-start gap-3">
            <div className="flex-shrink-0">
              <svg className="w-5 h-5 text-red-600" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="flex-1">
              <h3 className="text-sm font-semibold text-red-800">Error Loading Findings</h3>
              <p className="text-sm text-red-700 mt-1">{error}</p>
            </div>
          </div>
        </div>
      )}

      {!findings || !findings.findings || findings.findings.length === 0 ? (
        <div className="bg-white rounded-xl shadow-md p-12 text-center">
          <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-600 mb-2">No findings yet</h3>
          <p className="text-gray-500 mb-6">Run analytics first, then generate AI insights</p>
          <button
            onClick={generateFindings}
            disabled={loading}
            className="inline-flex items-center gap-2 px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50"
          >
            <Sparkles className="w-5 h-5" />
            Generate Insights
          </button>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Latest Insight */}
          {findings.latest_insight && (
            <div className="bg-gradient-to-br from-purple-50 to-blue-50 rounded-xl p-6 border border-purple-200 shadow-sm">
              <div className="flex items-center gap-2 mb-4">
                <div className="h-8 w-8 rounded-full bg-purple-100 flex items-center justify-center">
                  <Sparkles className="w-4 h-4 text-purple-600" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900">AI-Generated Insights</h3>
              </div>
              <div className="prose prose-sm max-w-none">
                <div className="whitespace-pre-wrap text-gray-700 leading-relaxed">{findings.latest_insight}</div>
              </div>
            </div>
          )}

          {/* Historical Findings */}
          {findings.findings.map((finding) => (
            <div key={finding.finding_id} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between mb-3">
                <h4 className="text-lg font-semibold text-gray-900">{finding.title}</h4>
                <span className="text-xs text-gray-500 bg-gray-50 px-2 py-1 rounded">
                  {new Date(finding.generated_at).toLocaleDateString()}
                </span>
              </div>
              <div className="prose prose-sm max-w-none">
                <div className="whitespace-pre-wrap text-gray-700 leading-relaxed">{finding.content}</div>
              </div>
              {finding.confidence && (
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="flex items-center gap-2">
                    <span className="text-sm text-gray-600">Confidence:</span>
                    <div className="flex-1 bg-gray-200 rounded-full h-2 max-w-xs">
                      <div 
                        className="bg-purple-600 h-2 rounded-full transition-all"
                        style={{ width: `${(finding.confidence * 100).toFixed(0)}%` }}
                      />
                    </div>
                    <span className="text-sm font-semibold text-gray-900">{(finding.confidence * 100).toFixed(0)}%</span>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default FindingsTab;
