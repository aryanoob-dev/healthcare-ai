import React, { useState, useEffect, useMemo } from 'react';
import { Heart, Upload, User, Clock, FileText, AlertCircle, CheckCircle, LogIn, LogOut, History, Search, Filter, Download, TrendingUp, Activity } from 'lucide-react';
import { api } from './api/api';

export default function HealthcareChatbot() {
    const [isLoggedIn, setIsLoggedIn] = useState(false);
    const [username, setUsername] = useState('');
    const [showLogin, setShowLogin] = useState(true);
    const [currentView, setCurrentView] = useState('consultation');

    const [loginData, setLoginData] = useState({ email: '', password: '' });
    const [registerData, setRegisterData] = useState({ username: '', email: '', password: '' });

    const [patientData, setPatientData] = useState({
        name: '',
        age: '',
        gender: '',
        mainProblem: '',
        symptoms: ''
    });

    const [uploadedImage, setUploadedImage] = useState(null);
    const [prediction, setPrediction] = useState(null);
    const [isLoading, setIsLoading] = useState(false);
    const [consultationHistory, setConsultationHistory] = useState([]);
    const [error, setError] = useState('');

    const [searchTerm, setSearchTerm] = useState('');
    const [filterSeverity, setFilterSeverity] = useState('all');
    const [sortBy, setSortBy] = useState('date');

    // Check if user is already logged in
    useEffect(() => {
        const token = localStorage.getItem('access_token');
        const savedUsername = localStorage.getItem('username');
        if (token && savedUsername) {
            setIsLoggedIn(true);
            setUsername(savedUsername);
            loadHistory();
        }
    }, []);

    // Load consultation history
    const loadHistory = async () => {
        try {
            const history = await api.getHistory();
            setConsultationHistory(history);
        } catch (err) {
            console.error('Failed to load history:', err);
        }
    };

    // Statistics calculation
    const stats = useMemo(() => {
        const total = consultationHistory.length;
        const severe = consultationHistory.filter(c => c.severity === 'severe').length;
        const moderate = consultationHistory.filter(c => c.severity === 'moderate').length;
        const mild = consultationHistory.filter(c => c.severity === 'mild').length;

        return { total, severe, moderate, mild };
    }, [consultationHistory]);

    const filteredConsultations = useMemo(() => {
        let filtered = consultationHistory.filter(c =>
            c.problem.toLowerCase().includes(searchTerm.toLowerCase()) ||
            c.diagnosis.toLowerCase().includes(searchTerm.toLowerCase())
        );

        if (filterSeverity !== 'all') {
            filtered = filtered.filter(c => c.severity === filterSeverity);
        }

        return filtered.sort((a, b) => {
            if (sortBy === 'date') {
                return new Date(b.date) - new Date(a.date);
            } else if (sortBy === 'severity') {
                const severityOrder = { severe: 3, moderate: 2, mild: 1 };
                return (severityOrder[b.severity] || 0) - (severityOrder[a.severity] || 0);
            }
            return 0;
        });
    }, [consultationHistory, searchTerm, filterSeverity, sortBy]);

    const handleLogin = async () => {
        if (!loginData.email || !loginData.password) {
            setError('Please fill in all fields');
            return;
        }

        setIsLoading(true);
        setError('');

        try {
            await api.login(loginData.email, loginData.password);
            localStorage.setItem('username', loginData.email.split('@')[0]);
            setIsLoggedIn(true);
            setUsername(loginData.email.split('@')[0]);
            await loadHistory();
        } catch (err) {
            setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
        } finally {
            setIsLoading(false);
        }
    };

    const handleRegister = async () => {
        if (!registerData.username || !registerData.email || !registerData.password) {
            setError('Please fill in all fields');
            return;
        }

        setIsLoading(true);
        setError('');

        try {
            await api.register(registerData.username, registerData.email, registerData.password);
            // Auto login after registration
            await api.login(registerData.email, registerData.password);
            localStorage.setItem('username', registerData.username);
            setIsLoggedIn(true);
            setUsername(registerData.username);
            await loadHistory();
        } catch (err) {
            setError(err.response?.data?.detail || 'Registration failed. Email may already exist.');
        } finally {
            setIsLoading(false);
        }
    };

    const handleLogout = () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('username');
        setIsLoggedIn(false);
        setUsername('');
        setLoginData({ email: '', password: '' });
        setRegisterData({ username: '', email: '', password: '' });
        setPrediction(null);
        setConsultationHistory([]);
        setCurrentView('consultation');
    };

    const handleImageUpload = (e) => {
        const file = e.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onloadend = () => {
                setUploadedImage({
                    file: file,
                    preview: reader.result,
                    name: file.name
                });
            };
            reader.readAsDataURL(file);
        }
    };

    const handleSubmit = async () => {
        if (!patientData.name || !patientData.age || !patientData.gender || !patientData.mainProblem) {
            setError('Please fill in all required fields');
            return;
        }

        setIsLoading(true);
        setError('');

        try {
            const result = await api.submitDiagnosis(patientData);
            setPrediction(result);
            await loadHistory(); // Refresh history
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to get diagnosis. Please try again.');
        } finally {
            setIsLoading(false);
        }
    };

    const exportHistory = () => {
        const dataStr = JSON.stringify(filteredConsultations, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        const url = URL.createObjectURL(dataBlob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `consultation_history_${new Date().toISOString().split('T')[0]}.json`;
        link.click();
    };

    const getSeverityColor = (severity) => {
        switch (severity) {
            case 'severe': return 'bg-red-100 text-red-800 border-red-300';
            case 'moderate': return 'bg-yellow-100 text-yellow-800 border-yellow-300';
            case 'mild': return 'bg-green-100 text-green-800 border-green-300';
            default: return 'bg-gray-100 text-gray-800 border-gray-300';
        }
    };

    if (!isLoggedIn) {
        return (
            <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 flex items-center justify-center p-4">
                <div className="bg-white rounded-3xl shadow-2xl w-full max-w-md overflow-hidden border border-gray-100">
                    <div className="bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 p-8 text-white">
                        <div className="flex items-center justify-center mb-4">
                            <div className="bg-white/20 p-4 rounded-full backdrop-blur-sm">
                                <Heart className="w-12 h-12" />
                            </div>
                        </div>
                        <h1 className="text-3xl font-bold text-center">AI Healthcare Assistant</h1>
                        <p className="text-center text-blue-100 mt-2">Your intelligent health companion</p>
                    </div>

                    <div className="p-8">
                        <div className="flex border-b border-gray-200 mb-6">
                            <button
                                onClick={() => { setShowLogin(true); setError(''); }}
                                className={`flex-1 py-3 font-semibold transition-all ${showLogin ? 'text-blue-600 border-b-2 border-blue-600' : 'text-gray-500 hover:text-gray-700'}`}
                            >
                                Login
                            </button>
                            <button
                                onClick={() => { setShowLogin(false); setError(''); }}
                                className={`flex-1 py-3 font-semibold transition-all ${!showLogin ? 'text-blue-600 border-b-2 border-blue-600' : 'text-gray-500 hover:text-gray-700'}`}
                            >
                                Register
                            </button>
                        </div>

                        {error && (
                            <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
                                {error}
                            </div>
                        )}

                        {showLogin ? (
                            <div className="space-y-5">
                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Email</label>
                                    <input
                                        type="email"
                                        value={loginData.email}
                                        onChange={(e) => setLoginData({ ...loginData, email: e.target.value })}
                                        className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                                        placeholder="your@email.com"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Password</label>
                                    <input
                                        type="password"
                                        value={loginData.password}
                                        onChange={(e) => setLoginData({ ...loginData, password: e.target.value })}
                                        className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                                        placeholder="Enter password"
                                    />
                                </div>
                                <button
                                    onClick={handleLogin}
                                    disabled={isLoading}
                                    className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white py-3 rounded-xl hover:shadow-lg transform hover:-translate-y-0.5 transition-all flex items-center justify-center gap-2 font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
                                >
                                    <LogIn className="w-5 h-5" />
                                    {isLoading ? 'Logging in...' : 'Login'}
                                </button>
                            </div>
                        ) : (
                            <div className="space-y-5">
                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Username</label>
                                    <input
                                        type="text"
                                        value={registerData.username}
                                        onChange={(e) => setRegisterData({ ...registerData, username: e.target.value })}
                                        className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all"
                                        placeholder="Choose username"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Email</label>
                                    <input
                                        type="email"
                                        value={registerData.email}
                                        onChange={(e) => setRegisterData({ ...registerData, email: e.target.value })}
                                        className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all"
                                        placeholder="your@email.com"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Password</label>
                                    <input
                                        type="password"
                                        value={registerData.password}
                                        onChange={(e) => setRegisterData({ ...registerData, password: e.target.value })}
                                        className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all"
                                        placeholder="Create password"
                                    />
                                </div>
                                <button
                                    onClick={handleRegister}
                                    disabled={isLoading}
                                    className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 text-white py-3 rounded-xl hover:shadow-lg transform hover:-translate-y-0.5 transition-all flex items-center justify-center gap-2 font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
                                >
                                    <User className="w-5 h-5" />
                                    {isLoading ? 'Registering...' : 'Register'}
                                </button>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
            <div className="max-w-7xl mx-auto p-4 md:p-6">
                {/* Header */}
                <div className="bg-white rounded-3xl shadow-lg p-6 mb-6 border border-gray-100">
                    <div className="flex items-center justify-between flex-wrap gap-4">
                        <div className="flex items-center gap-4">
                            <div className="bg-gradient-to-br from-blue-600 to-indigo-600 p-3 rounded-2xl">
                                <Heart className="w-8 h-8 text-white" />
                            </div>
                            <div>
                                <h1 className="text-2xl md:text-3xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                                    AI Healthcare Assistant
                                </h1>
                                <p className="text-sm text-gray-600">Welcome back, <span className="font-semibold">{username}</span></p>
                            </div>
                        </div>
                        <button
                            onClick={handleLogout}
                            className="flex items-center gap-2 px-5 py-2.5 bg-gray-100 hover:bg-gray-200 rounded-xl transition-all font-medium"
                        >
                            <LogOut className="w-4 h-4" />
                            Logout
                        </button>
                    </div>
                </div>

                {/* Stats Dashboard */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                    <div className="bg-white rounded-2xl shadow-md p-5 border border-gray-100">
                        <div className="flex items-center justify-between">
                            <div>
                                <p className="text-gray-600 text-sm font-medium">Total</p>
                                <p className="text-3xl font-bold text-gray-800">{stats.total}</p>
                            </div>
                            <Activity className="w-10 h-10 text-blue-500 opacity-50" />
                        </div>
                    </div>
                    <div className="bg-white rounded-2xl shadow-md p-5 border border-green-100">
                        <div className="flex items-center justify-between">
                            <div>
                                <p className="text-gray-600 text-sm font-medium">Mild</p>
                                <p className="text-3xl font-bold text-green-600">{stats.mild}</p>
                            </div>
                            <CheckCircle className="w-10 h-10 text-green-500 opacity-50" />
                        </div>
                    </div>
                    <div className="bg-white rounded-2xl shadow-md p-5 border border-yellow-100">
                        <div className="flex items-center justify-between">
                            <div>
                                <p className="text-gray-600 text-sm font-medium">Moderate</p>
                                <p className="text-3xl font-bold text-yellow-600">{stats.moderate}</p>
                            </div>
                            <AlertCircle className="w-10 h-10 text-yellow-500 opacity-50" />
                        </div>
                    </div>
                    <div className="bg-white rounded-2xl shadow-md p-5 border border-red-100">
                        <div className="flex items-center justify-between">
                            <div>
                                <p className="text-gray-600 text-sm font-medium">Severe</p>
                                <p className="text-3xl font-bold text-red-600">{stats.severe}</p>
                            </div>
                            <TrendingUp className="w-10 h-10 text-red-500 opacity-50" />
                        </div>
                    </div>
                </div>

                {/* Navigation */}
                <div className="bg-white rounded-2xl shadow-lg p-4 mb-6 border border-gray-100">
                    <div className="flex gap-3 flex-wrap">
                        <button
                            onClick={() => setCurrentView('consultation')}
                            className={`flex items-center gap-2 px-6 py-3 rounded-xl transition-all font-semibold ${currentView === 'consultation'
                                    ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md'
                                    : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
                                }`}
                        >
                            <FileText className="w-5 h-5" />
                            New Consultation
                        </button>
                        <button
                            onClick={() => setCurrentView('history')}
                            className={`flex items-center gap-2 px-6 py-3 rounded-xl transition-all font-semibold ${currentView === 'history'
                                    ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md'
                                    : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
                                }`}
                        >
                            <History className="w-5 h-5" />
                            History ({consultationHistory.length})
                        </button>
                    </div>
                </div>

                {error && (
                    <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-2xl text-red-700">
                        {error}
                    </div>
                )}

                {currentView === 'consultation' ? (
                    <div className="grid lg:grid-cols-2 gap-6">
                        {/* Patient Form */}
                        <div className="bg-white rounded-3xl shadow-lg p-6 md:p-8 border border-gray-100">
                            <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-2">
                                <User className="w-6 h-6 text-blue-600" />
                                Patient Information
                            </h2>

                            <div className="space-y-5">
                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Full Name *</label>
                                    <input
                                        type="text"
                                        value={patientData.name}
                                        onChange={(e) => setPatientData({ ...patientData, name: e.target.value })}
                                        className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                                        placeholder="Enter your name"
                                    />
                                </div>

                                <div className="grid grid-cols-2 gap-4">
                                    <div>
                                        <label className="block text-sm font-semibold text-gray-700 mb-2">Age *</label>
                                        <input
                                            type="number"
                                            value={patientData.age}
                                            onChange={(e) => setPatientData({ ...patientData, age: e.target.value })}
                                            className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                                            placeholder="Age"
                                        />
                                    </div>
                                    <div>
                                        <label className="block text-sm font-semibold text-gray-700 mb-2">Gender *</label>
                                        <select
                                            value={patientData.gender}
                                            onChange={(e) => setPatientData({ ...patientData, gender: e.target.value })}
                                            className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                                        >
                                            <option value="">Select</option>
                                            <option value="Male">Male</option>
                                            <option value="Female">Female</option>
                                            <option value="Other">Other</option>
                                        </select>
                                    </div>
                                </div>

                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Main Problem *</label>
                                    <textarea
                                        value={patientData.mainProblem}
                                        onChange={(e) => setPatientData({ ...patientData, mainProblem: e.target.value })}
                                        className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all h-24 resize-none"
                                        placeholder="Describe your main health concern"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Additional Symptoms</label>
                                    <textarea
                                        value={patientData.symptoms}
                                        onChange={(e) => setPatientData({ ...patientData, symptoms: e.target.value })}
                                        className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all h-24 resize-none"
                                        placeholder="List any other symptoms you're experiencing"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-semibold text-gray-700 mb-2">Upload Medical Document (Optional)</label>
                                    <div className="border-2 border-dashed border-gray-300 rounded-xl p-6 text-center hover:border-blue-500 transition-all cursor-pointer">
                                        <input
                                            type="file"
                                            onChange={handleImageUpload}
                                            accept="image/*,.pdf"
                                            className="hidden"
                                            id="file-upload"
                                        />
                                        <label htmlFor="file-upload" className="cursor-pointer">
                                            <Upload className="w-10 h-10 text-gray-400 mx-auto mb-2" />
                                            <p className="text-sm text-gray-600">Click to upload prescription or report</p>
                                            {uploadedImage && (
                                                <p className="text-xs text-blue-600 mt-2 font-medium">✓ {uploadedImage.name}</p>
                                            )}
                                        </label>
                                    </div>
                                </div>

                                <button
                                    onClick={handleSubmit}
                                    disabled={isLoading}
                                    className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white py-4 rounded-xl hover:shadow-xl transform hover:-translate-y-0.5 transition-all font-bold text-lg disabled:opacity-50 disabled:cursor-not-allowed"
                                >
                                    {isLoading ? 'Analyzing...' : 'Get Diagnosis'}
                                </button>
                            </div>
                        </div>

                        {/* Results */}
                        <div className="bg-white rounded-3xl shadow-lg p-6 md:p-8 border border-gray-100">
                            <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-2">
                                <Activity className="w-6 h-6 text-blue-600" />
                                Diagnosis Results
                            </h2>

                            {!prediction ? (
                                <div className="text-center py-16">
                                    <Heart className="w-20 h-20 text-gray-300 mx-auto mb-4" />
                                    <p className="text-gray-500">Fill in the form and click "Get Diagnosis" to see results</p>
                                </div>
                            ) : (
                                <div className="space-y-6">
                                    <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-2xl p-6 border-2 border-blue-200">
                                        <div className="flex items-start justify-between mb-3">
                                            <h3 className="text-xl font-bold text-gray-800">{prediction.diagnosis}</h3>
                                            <span className={`px-3 py-1 rounded-full text-xs font-bold ${getSeverityColor(prediction.severity)}`}>
                                                {prediction.severity?.toUpperCase()}
                                            </span>
                                        </div>
                                        <p className="text-sm text-gray-700 mb-3">{prediction.description}</p>
                                        <div className="flex items-center gap-2 text-sm">
                                            <CheckCircle className="w-4 h-4 text-green-600" />
                                            <span className="font-semibold text-gray-700">Confidence: {prediction.confidence}</span>
                                        </div>
                                        <div className="mt-2 text-sm text-gray-600">
                                            <span className="font-semibold">Speciality:</span> {prediction.speciality}
                                        </div>
                                    </div>

                                    <div className="bg-yellow-50 rounded-2xl p-5 border-2 border-yellow-200">
                                        <h4 className="font-bold text-gray-800 mb-3 flex items-center gap-2">
                                            <AlertCircle className="w-5 h-5 text-yellow-600" />
                                            Recommendations
                                        </h4>
                                        <ul className="space-y-2">
                                            {prediction.recommendations?.map((rec, idx) => (
                                                <li key={idx} className="flex items-start gap-2 text-sm text-gray-700">
                                                    <span className="text-yellow-600 font-bold">•</span>
                                                    <span>{rec}</span>
                                                </li>
                                            ))}
                                        </ul>
                                    </div>

                                    <div className="bg-red-50 rounded-2xl p-5 border-2 border-red-200">
                                        <h4 className="font-bold text-gray-800 mb-2 flex items-center gap-2">
                                            <AlertCircle className="w-5 h-5 text-red-600" />
                                            When to Seek Help
                                        </h4>
                                        <p className="text-sm text-gray-700">{prediction.when_to_seek_help}</p>
                                    </div>

                                    {prediction.other_conditions && prediction.other_conditions.length > 0 && (
                                        <div className="bg-gray-50 rounded-2xl p-5 border-2 border-gray-200">
                                            <h4 className="font-bold text-gray-800 mb-3">Other Possible Conditions</h4>
                                            <div className="flex flex-wrap gap-2">
                                                {prediction.other_conditions.map((condition, idx) => (
                                                    <span key={idx} className="px-3 py-1 bg-white rounded-lg text-sm text-gray-700 border border-gray-300">
                                                        {condition}
                                                    </span>
                                                ))}
                                            </div>
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    </div>
                ) : (
                    <div className="bg-white rounded-3xl shadow-lg p-6 md:p-8 border border-gray-100">
                        <div className="flex items-center justify-between mb-6 flex-wrap gap-4">
                            <h2 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
                                <History className="w-6 h-6 text-blue-600" />
                                Consultation History
                            </h2>
                            <button
                                onClick={exportHistory}
                                className="flex items-center gap-2 px-5 py-2.5 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-all font-semibold"
                            >
                                <Download className="w-4 h-4" />
                                Export
                            </button>
                        </div>

                        {/* Filters */}
                        <div className="grid md:grid-cols-3 gap-4 mb-6">
                            <div className="relative">
                                <Search className="w-5 h-5 text-gray-400 absolute left-3 top-1/2 transform -translate-y-1/2" />
                                <input
                                    type="text"
                                    value={searchTerm}
                                    onChange={(e) => setSearchTerm(e.target.value)}
                                    placeholder="Search consultations..."
                                    className="w-full pl-10 pr-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                                />
                            </div>
                            <select
                                value={filterSeverity}
                                onChange={(e) => setFilterSeverity(e.target.value)}
                                className="px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                            >
                                <option value="all">All Severities</option>
                                <option value="mild">Mild</option>
                                <option value="moderate">Moderate</option>
                                <option value="severe">Severe</option>
                            </select>
                            <select
                                value={sortBy}
                                onChange={(e) => setSortBy(e.target.value)}
                                className="px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                            >
                                <option value="date">Sort by Date</option>
                                <option value="severity">Sort by Severity</option>
                            </select>
                        </div>

                        {/* History List */}
                        <div className="space-y-4 max-h-[600px] overflow-y-auto">
                            {filteredConsultations.length === 0 ? (
                                <div className="text-center py-16">
                                    <History className="w-20 h-20 text-gray-300 mx-auto mb-4" />
                                    <p className="text-gray-500">No consultations found</p>
                                </div>
                            ) : (
                                filteredConsultations.map((consultation, idx) => (
                                    <div key={idx} className="bg-gradient-to-r from-gray-50 to-blue-50 rounded-2xl p-5 border-2 border-gray-200 hover:border-blue-300 transition-all">
                                        <div className="flex items-start justify-between flex-wrap gap-3">
                                            <div className="flex-1">
                                                <div className="flex items-center gap-3 mb-2">
                                                    <Clock className="w-4 h-4 text-gray-500" />
                                                    <span className="text-sm text-gray-600 font-medium">{consultation.date}</span>
                                                    <span className={`px-3 py-1 rounded-full text-xs font-bold border ${getSeverityColor(consultation.severity)}`}>
                                                        {consultation.severity?.toUpperCase()}
                                                    </span>
                                                </div>
                                                <h3 className="font-bold text-gray-800 mb-1">{consultation.problem}</h3>
                                                <p className="text-sm text-gray-700">
                                                    <span className="font-semibold">Diagnosis:</span> {consultation.diagnosis}
                                                </p>
                                                <p className="text-sm text-gray-600 mt-1">
                                                    <span className="font-semibold">Confidence:</span> {consultation.confidence}
                                                </p>
                                            </div>
                                        </div>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
