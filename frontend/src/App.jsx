import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import {
  Upload,
  FileText,
  Globe,
  TrendingUp,
  CheckCircle,
  AlertCircle,
  BarChart3,
  Sparkles
} from 'lucide-react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';
import './App.css';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

// Continent colors and icons
const CONTINENT_STYLES = {
  "Europe": { color: "#6366f1", gradient: "linear-gradient(135deg, #6366f1, #8b5cf6)" },
  "Asia": { color: "#f59e0b", gradient: "linear-gradient(135deg, #f59e0b, #ef4444)" },
  "Americas": { color: "#10b981", gradient: "linear-gradient(135deg, #10b981, #06b6d4)" },
  "Africa": { color: "#ec4899", gradient: "linear-gradient(135deg, #ec4899, #f43f5e)" },
  "Middle East": { color: "#8b5cf6", gradient: "linear-gradient(135deg, #8b5cf6, #d946ef)" }
};

function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const canvasRef = useRef(null);

  const onFileChange = (e) => {
    const f = e.target.files[0];
    if (f) {
      setFile(f);
      setPreview(URL.createObjectURL(f));
      setAnalysis(null);
      setError(null);
    }
  };

  const runAnalysis = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post(`${API_BASE}/analyze`, formData);
      setAnalysis(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Analysis failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (analysis?.viz_strokes && canvasRef.current && preview) {
      const canvas = canvasRef.current;
      const img = new Image();
      img.src = preview;
      img.onload = () => {
        canvas.width = img.width;
        canvas.height = img.height;
        const ctx = canvas.getContext('2d');
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.lineWidth = 2;

        const maxCurve = Math.max(...analysis.viz_strokes.map(s => s.curvature), 0.1);

        analysis.viz_strokes.forEach(strokeSeg => {
          const coords = strokeSeg.coords;
          const curvature = strokeSeg.curvature;

          if (coords.length < 2) return;

          const normalized = Math.min(curvature / maxCurve, 1);
          const hue = (1 - normalized) * 240;
          ctx.strokeStyle = `hsl(${hue}, 80%, 60%)`;

          ctx.beginPath();
          ctx.moveTo(coords[0][1], coords[0][0]);
          for (let i = 1; i < coords.length; i++) {
            ctx.lineTo(coords[i][1], coords[i][0]);
          }
          ctx.stroke();
        });
      };
    }
  }, [analysis, preview]);

  const renderChart = (data, color) => {
    if (!data) return null;
    return (
      <Bar
        options={{
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            x: { display: false },
            y: { display: false, beginAtZero: true }
          }
        }}
        data={{
          labels: data.bins.slice(0, -1),
          datasets: [{
            data: data.hist,
            backgroundColor: color,
            borderRadius: 4,
          }]
        }}
      />
    );
  };

  const continent = analysis?.prediction?.label;
  const continentStyle = continent ? CONTINENT_STYLES[continent] : null;

  return (
    <div className="app-container fade-in">
      <header className="header">
        <div className="header-left">
          <div className="logo">
            <Sparkles size={24} color="white" />
          </div>
          <div>
            <div className="header-title">SignatureAI</div>
            <div className="header-subtitle">Forensic Signature Analysis Platform</div>
          </div>
        </div>
        <div className="status-badge success">
          <div className="status-indicator"></div>
          System Online
        </div>
      </header>

      <main className="main-content">
        {/* Upload Section */}
        <section className="upload-section">
          <div className="card slide-in">
            <h2 className="card-title">
              <Upload size={20} />
              Upload Signature
            </h2>
            <div
              className="dropzone"
              onClick={() => document.getElementById('fileInput').click()}
            >
              <div className="dropzone-icon">
                <FileText size={48} />
              </div>
              <div className="dropzone-text">Click to upload signature</div>
              <div className="dropzone-hint">PNG, JPG up to 10MB</div>
              <input
                id="fileInput"
                type="file"
                hidden
                onChange={onFileChange}
                accept="image/*"
              />
            </div>
            {file && (
              <div className="file-info fade-in">
                <div className="file-icon">
                  <FileText size={20} />
                </div>
                <div className="file-details">
                  <div className="file-name">{file.name}</div>
                  <div className="file-size">{(file.size / 1024).toFixed(2)} KB</div>
                </div>
              </div>
            )}
            {file && (
              <button
                className="btn btn-full fade-in"
                onClick={runAnalysis}
                disabled={loading}
              >
                {loading ? "Analyzing..." : "Analyze Signature"}
              </button>
            )}
          </div>

          <div className="card slide-in">
            <h2 className="card-title">
              <AlertCircle size={20} />
              Important Notice
            </h2>
            <div className="alert alert-warning">
              <AlertCircle size={16} />
              <div>
                <div style={{ fontWeight: 600, marginBottom: '0.25rem' }}>Style Analysis Only</div>
                <div style={{ fontSize: '0.75rem' }}>
                  This system analyzes writing style patterns, not individual identity.
                  Results indicate probable continental writing influence based on stroke characteristics.
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Viewport */}
        <section className="viewport">
          {!preview && (
            <div className="viewport-placeholder">
              <div className="viewport-placeholder-icon">
                <Globe size={64} />
              </div>
              <div style={{ fontSize: '1.125rem', fontWeight: 500 }}>
                Awaiting Signature Upload
              </div>
              <div style={{ fontSize: '0.875rem', marginTop: '0.5rem' }}>
                Upload a signature to begin analysis
              </div>
            </div>
          )}
          {preview && (
            <>
              <img src={preview} className="signature-preview" alt="Signature" />
              <canvas ref={canvasRef} className="signature-overlay" />
              <div className="curvature-legend">
                <div className="legend-title">Curvature Analysis</div>
                <div className="legend-gradient">
                  <div className="gradient-bar"></div>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                    Low → High
                  </span>
                </div>
              </div>
            </>
          )}
        </section>

        {/* Analysis Panel */}
        <section className="analysis-panel">
          {error && (
            <div className="alert alert-error fade-in">
              <AlertCircle size={20} />
              <div>{error}</div>
            </div>
          )}

          {!analysis && !error && (
            <div className="card" style={{ textAlign: 'center', padding: '3rem 1.5rem' }}>
              <BarChart3 size={48} style={{ margin: '0 auto 1rem', opacity: 0.3 }} />
              <div style={{ color: 'var(--text-muted)' }}>
                No analysis available
              </div>
            </div>
          )}

          {analysis && analysis.is_valid && (
            <>
              <div className="result-card fade-in">
                <div
                  className="continent-badge"
                  style={{ background: continentStyle?.gradient }}
                >
                  <Globe size={20} />
                  {continent}
                </div>

                <div style={{ fontSize: '1.125rem', fontWeight: 600, marginBottom: '0.5rem' }}>
                  {analysis.prediction.continent_info?.description}
                </div>

                <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
                  {analysis.prediction.continent_info?.characteristics}
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                  <span style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
                    Confidence
                  </span>
                  <span style={{ fontSize: '1.25rem', fontWeight: 700, color: continentStyle?.color }}>
                    {Math.round(analysis.prediction.confidence * 100)}%
                  </span>
                </div>
                <div className="confidence-bar">
                  <div
                    className="confidence-fill"
                    style={{
                      width: `${analysis.prediction.confidence * 100}%`,
                      background: continentStyle?.gradient
                    }}
                  ></div>
                </div>

                <div className="info-grid">
                  <div className="info-item">
                    <span className="info-label">Typical Scripts:</span>
                    <span className="info-value">
                      {analysis.prediction.continent_info?.typical_scripts}
                    </span>
                  </div>
                  <div className="info-item">
                    <span className="info-label">Status:</span>
                    <span className="info-value" style={{ color: analysis.reliable ? 'var(--secondary)' : 'var(--warning)' }}>
                      {analysis.reliable ? 'High Confidence' : 'Low Confidence'}
                    </span>
                  </div>
                </div>
              </div>

              <div className="card fade-in">
                <h2 className="card-title">
                  <TrendingUp size={20} />
                  Stroke Distributions
                </h2>

                <div style={{ marginBottom: '1.5rem' }}>
                  <div className="metric-label" style={{ marginBottom: '0.5rem' }}>
                    Orientation Distribution
                  </div>
                  <div className="chart-container">
                    {renderChart(analysis.distributions.orientations, continentStyle?.color || '#6366f1')}
                  </div>
                </div>

                <div>
                  <div className="metric-label" style={{ marginBottom: '0.5rem' }}>
                    Curvature Distribution
                  </div>
                  <div className="chart-container">
                    {renderChart(analysis.distributions.curvatures, '#10b981')}
                  </div>
                </div>
              </div>

              <div className="card fade-in">
                <h2 className="card-title">
                  <CheckCircle size={20} />
                  Analysis Metrics
                </h2>
                <div className="metric-grid">
                  <div className="metric-item">
                    <div className="metric-value">{analysis.num_strokes}</div>
                    <div className="metric-label">Stroke Segments</div>
                  </div>
                  <div className="metric-item">
                    <div className="metric-value">
                      {analysis.distributions.orientations?.entropy.toFixed(2)}
                    </div>
                    <div className="metric-label">Entropy</div>
                  </div>
                </div>
              </div>
            </>
          )}

          {analysis && !analysis.is_valid && (
            <div className="alert alert-error fade-in">
              <AlertCircle size={20} />
              <div>
                <div style={{ fontWeight: 600, marginBottom: '0.25rem' }}>Analysis Rejected</div>
                <div>{analysis.rejection_reason}</div>
              </div>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;
