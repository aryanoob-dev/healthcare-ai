import React, { useState } from 'react';
import { Upload, X, FileImage, AlertCircle, CheckCircle } from 'lucide-react';
import apiClient from './api/api';

const ImageDiagnosis = () => {
    const [selectedFile, setSelectedFile] = useState(null);
    const [preview, setPreview] = useState(null);
    const [modality, setModality] = useState('xray'); // 'xray' or 'ct'
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);

    const handleFileSelect = (e) => {
        const file = e.target.files[0];
        if (file) {
            setSelectedFile(file);
            setError(null);
            setResult(null);

            // Create preview
            const reader = new FileReader();
            reader.onloadend = () => {
                setPreview(reader.result);
            };
            reader.readAsDataURL(file);
        }
    };

    const handleAnalyze = async () => {
        if (!selectedFile) {
            setError('Please select an image first');
            return;
        }

        setLoading(true);
        setError(null);

        try {
            const formData = new FormData();
            formData.append('file', selectedFile);

            const endpoint = modality === 'xray' ? '/image/analyze-xray' : '/image/analyze-ct';
            const response = await apiClient.post(endpoint, formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            });

            setResult(response.data);
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to analyze image');
        } finally {
            setLoading(false);
        }
    };

    const clearImage = () => {
        setSelectedFile(null);
        setPreview(null);
        setResult(null);
        setError(null);
    };

    const getSeverityColor = (severity) => {
        switch (severity) {
            case 'severe': return 'text-red-600 bg-red-50';
            case 'moderate': return 'text-orange-600 bg-orange-50';
            case 'mild': return 'text-green-600 bg-green-50';
            default: return 'text-gray-600 bg-gray-50';
        }
    };

    return (
        <div className="max-w-6xl mx-auto p-6">
            <div className="bg-white rounded-2xl shadow-xl p-8">
                <h2 className="text-3xl font-bold text-gray-800 mb-6">Medical Image Analysis</h2>

                {/* Modality Selection */}
                <div className="mb-6">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                        Select Image Type
                    </label>
                    <div className="flex gap-4">
                        <button
                            onClick={() => setModality('xray')}
                            className={`px-6 py-3 rounded-lg font-medium transition-all ${modality === 'xray'
                                    ? 'bg-blue-600 text-white shadow-lg'
                                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                                }`}
                        >
                            Chest X-ray
                        </button>
                        <button
                            onClick={() => setModality('ct')}
                            className={`px-6 py-3 rounded-lg font-medium transition-all ${modality === 'ct'
                                    ? 'bg-blue-600 text-white shadow-lg'
                                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                                }`}
                        >
                            CT Scan
                        </button>
                    </div>
                </div>

                {/* Upload Area */}
                <div className="mb-6">
                    {!preview ? (
                        <label className="flex flex-col items-center justify-center w-full h-64 border-2 border-dashed border-gray-300 rounded-lg cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-all">
                            <div className="flex flex-col items-center justify-center pt-5 pb-6">
                                <Upload className="w-12 h-12 text-gray-400 mb-3" />
                                <p className="mb-2 text-sm text-gray-500">
                                    <span className="font-semibold">Click to upload</span> or drag and drop
                                </p>
                                <p className="text-xs text-gray-500">PNG, JPG, JPEG (MAX. 10MB)</p>
                            </div>
                            <input
                                type="file"
                                className="hidden"
                                accept="image/*"
                                onChange={handleFileSelect}
                            />
                        </label>
                    ) : (
                        <div className="relative">
                            <img
                                src={preview}
                                alt="Preview"
                                className="w-full h-96 object-contain bg-gray-100 rounded-lg"
                            />
                            <button
                                onClick={clearImage}
                                className="absolute top-2 right-2 p-2 bg-red-500 text-white rounded-full hover:bg-red-600 transition-colors"
                            >
                                <X className="w-5 h-5" />
                            </button>
                        </div>
                    )}
                </div>

                {/* Analyze Button */}
                {preview && !result && (
                    <button
                        onClick={handleAnalyze}
                        disabled={loading}
                        className="w-full py-4 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg font-semibold hover:from-blue-700 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        {loading ? (
                            <span className="flex items-center justify-center">
                                <svg className="animate-spin h-5 w-5 mr-3" viewBox="0 0 24 24">
                                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                                </svg>
                                Analyzing Image...
                            </span>
                        ) : (
                            'Analyze Image'
                        )}
                    </button>
                )}

                {/* Error Message */}
                {error && (
                    <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start">
                        <AlertCircle className="w-5 h-5 text-red-600 mr-3 mt-0.5" />
                        <p className="text-red-700">{error}</p>
                    </div>
                )}

                {/* Results */}
                {result && (
                    <div className="mt-6 space-y-4">
                        <div className="bg-gradient-to-r from-blue-50 to-purple-50 p-6 rounded-lg border border-blue-200">
                            <div className="flex items-center justify-between mb-4">
                                <h3 className="text-xl font-bold text-gray-800">Analysis Results</h3>
                                <CheckCircle className="w-6 h-6 text-green-600" />
                            </div>

                            {/* Primary Diagnosis */}
                            <div className="mb-4">
                                <label className="text-sm font-medium text-gray-600">Primary Finding</label>
                                <p className="text-2xl font-bold text-gray-800">{result.diagnosis}</p>
                            </div>

                            {/* Confidence */}
                            <div className="mb-4">
                                <label className="text-sm font-medium text-gray-600">Confidence</label>
                                <p className="text-xl font-semibold text-blue-600">{result.confidence}</p>
                            </div>

                            {/* Severity */}
                            <div className="mb-4">
                                <label className="text-sm font-medium text-gray-600">Severity</label>
                                <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${getSeverityColor(result.severity)}`}>
                                    {result.severity.toUpperCase()}
                                </span>
                            </div>

                            {/* All Findings */}
                            {result.all_findings && result.all_findings.length > 1 && (
                                <div className="mb-4">
                                    <label className="text-sm font-medium text-gray-600 mb-2 block">Other Possible Findings</label>
                                    <div className="space-y-2">
                                        {result.all_findings.slice(1).map((finding, idx) => (
                                            <div key={idx} className="flex justify-between items-center bg-white p-3 rounded-lg">
                                                <span className="text-gray-700">{finding.finding}</span>
                                                <span className="text-gray-500 text-sm">{finding.confidence.toFixed(1)}%</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {/* Recommendations */}
                            <div className="mb-4">
                                <label className="text-sm font-medium text-gray-600 mb-2 block">Recommendations</label>
                                <ul className="space-y-2">
                                    {result.recommendations.map((rec, idx) => (
                                        <li key={idx} className="flex items-start">
                                            <span className="text-blue-600 mr-2">•</span>
                                            <span className="text-gray-700">{rec}</span>
                                        </li>
                                    ))}
                                </ul>
                            </div>

                            {/* Warning */}
                            <div className="mt-4 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                                <p className="text-sm text-yellow-800">
                                    <strong>Important:</strong> {result.when_to_seek_help}
                                </p>
                            </div>
                        </div>

                        {/* New Analysis Button */}
                        <button
                            onClick={clearImage}
                            className="w-full py-3 bg-gray-600 text-white rounded-lg font-semibold hover:bg-gray-700 transition-colors"
                        >
                            Analyze Another Image
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
};

export default ImageDiagnosis;
