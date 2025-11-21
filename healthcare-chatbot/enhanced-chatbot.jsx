import React, { useState, useEffect, useMemo } from 'react';
import { Heart, Upload, User, Clock, FileText, AlertCircle, CheckCircle, LogIn, LogOut, History, Search, Filter, Download, TrendingUp, Activity } from 'lucide-react';

// Enhanced disease database with more conditions
const DISEASE_DATABASE = {
  'Tension Headache': {
    symptoms: ['persistent headache', 'pressure around head', 'muscle tension', 'fatigue'],
    description: 'Most common type of headache caused by stress, poor posture, or muscle tension.',
    recommendations: ['Stress management', 'Good posture', 'Regular breaks', 'NSAIDs', 'Adequate sleep'],
    severity: 'mild',
    speciality: 'Neurology'
  },
  'Migraine': {
    symptoms: ['severe headache', 'nausea', 'light sensitivity', 'aura', 'throbbing pain'],
    description: 'Intense throbbing headache often accompanied by nausea and sensitivity to light.',
    recommendations: ['Dark quiet room', 'Migraine medication', 'Avoid triggers', 'Stay hydrated', 'Rest'],
    severity: 'moderate',
    speciality: 'Neurology'
  },
  'Type 2 Diabetes': {
    symptoms: ['frequent urination', 'excessive thirst', 'fatigue', 'blurred vision', 'slow healing'],
    description: 'Chronic condition affecting blood sugar regulation.',
    recommendations: ['Diet modification', 'Regular exercise', 'Blood sugar monitoring', 'Medication', 'Weight management'],
    severity: 'severe',
    speciality: 'Endocrinology'
  },
  'Hypertension': {
    symptoms: ['high blood pressure', 'headaches', 'shortness of breath', 'nosebleeds', 'dizziness'],
    description: 'Persistently elevated blood pressure that can damage blood vessels.',
    recommendations: ['Low sodium diet', 'Regular exercise', 'Stress reduction', 'Medication', 'Regular monitoring'],
    severity: 'severe',
    speciality: 'Cardiology'
  },
  'Asthma': {
    symptoms: ['wheezing', 'shortness of breath', 'chest tightness', 'coughing', 'difficulty breathing'],
    description: 'Chronic respiratory condition causing airway inflammation and narrowing.',
    recommendations: ['Inhaler use', 'Avoid triggers', 'Action plan', 'Regular monitoring', 'Emergency plan'],
    severity: 'moderate',
    speciality: 'Pulmonology'
  },
  'Gastroenteritis': {
    symptoms: ['nausea', 'vomiting', 'diarrhea', 'stomach cramps', 'fever'],
    description: 'Inflammation of the digestive tract, usually caused by viral or bacterial infection.',
    recommendations: ['Stay hydrated', 'Rest', 'Bland diet', 'Electrolyte replacement', 'Avoid dairy'],
    severity: 'mild',
    speciality: 'Gastroenterology'
  },
  'Allergic Rhinitis': {
    symptoms: ['sneezing', 'runny nose', 'itchy eyes', 'congestion', 'post-nasal drip'],
    description: 'Allergic reaction to airborne substances causing nasal inflammation.',
    recommendations: ['Antihistamines', 'Avoid allergens', 'Nasal spray', 'Air purifier', 'Allergy testing'],
    severity: 'mild',
    speciality: 'Allergy & Immunology'
  },
  'Pneumonia': {
    symptoms: ['cough', 'fever', 'chest pain', 'difficulty breathing', 'fatigue'],
    description: 'Infection causing inflammation in the air sacs of the lungs.',
    recommendations: ['Antibiotics', 'Rest', 'Fluids', 'Oxygen therapy', 'Hospital care if severe'],
    severity: 'severe',
    speciality: 'Pulmonology'
  }
};

// Comprehensive consultation history
const INITIAL_CONSULTATIONS = [
  { date: '2025-11-15', problem: 'Persistent headache', diagnosis: 'Tension Headache', confidence: 'High (85%)', severity: 'mild' },
  { date: '2025-11-10', problem: 'Sore throat and fever', diagnosis: 'Viral Pharyngitis', confidence: 'High (82%)', severity: 'mild' },
  { date: '2025-11-05', problem: 'Lower back pain', diagnosis: 'Muscle Strain', confidence: 'Medium (72%)', severity: 'mild' },
  { date: '2025-10-28', problem: 'Seasonal allergies', diagnosis: 'Allergic Rhinitis', confidence: 'High (88%)', severity: 'mild' },
  { date: '2025-10-20', problem: 'Upset stomach and nausea', diagnosis: 'Gastroenteritis', confidence: 'Medium (75%)', severity: 'mild' },
  { date: '2025-10-12', problem: 'Skin rash on arms', diagnosis: 'Contact Dermatitis', confidence: 'High (80%)', severity: 'mild' },
  { date: '2025-10-05', problem: 'Chest congestion and cough', diagnosis: 'Acute Bronchitis', confidence: 'High (83%)', severity: 'moderate' },
  { date: '2025-09-28', problem: 'Knee pain after exercise', diagnosis: 'Patellofemoral Pain', confidence: 'Medium (70%)', severity: 'mild' },
  { date: '2025-09-20', problem: 'Difficulty sleeping', diagnosis: 'Insomnia', confidence: 'Medium (68%)', severity: 'moderate' },
  { date: '2025-09-15', problem: 'Eye irritation', diagnosis: 'Conjunctivitis', confidence: 'High (85%)', severity: 'mild' },
  { date: '2025-09-08', problem: 'Dizziness', diagnosis: 'Vertigo', confidence: 'Medium (73%)', severity: 'moderate' },
  { date: '2025-09-01', problem: 'Recurring migraines', diagnosis: 'Chronic Migraine', confidence: 'High (87%)', severity: 'moderate' },
  { date: '2025-08-25', problem: 'Joint pain in hands', diagnosis: 'Osteoarthritis', confidence: 'Medium (71%)', severity: 'moderate' },
  { date: '2025-08-18', problem: 'Acid reflux', diagnosis: 'GERD', confidence: 'High (84%)', severity: 'moderate' },
  { date: '2025-08-10', problem: 'Fatigue', diagnosis: 'Vitamin D Deficiency', confidence: 'Medium (69%)', severity: 'mild' },
  { date: '2025-08-03', problem: 'Frequent urination', diagnosis: 'Type 2 Diabetes', confidence: 'High (89%)', severity: 'severe' },
  { date: '2025-07-28', problem: 'Shortness of breath', diagnosis: 'Asthma', confidence: 'High (86%)', severity: 'moderate' },
  { date: '2025-07-20', problem: 'Chest pain', diagnosis: 'Anxiety Disorder', confidence: 'Medium (74%)', severity: 'moderate' },
  { date: '2025-07-15', problem: 'Severe abdominal pain', diagnosis: 'Appendicitis', confidence: 'High (91%)', severity: 'severe' },
  { date: '2025-07-08', problem: 'Neck stiffness', diagnosis: 'Cervical Spondylosis', confidence: 'Medium (76%)', severity: 'moderate' }
];

export default function HealthcareChatbot() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [username, setUsername] = useState('');
  const [showLogin, setShowLogin] = useState(true);
  const [currentView, setCurrentView] = useState('consultation');
  
  const [loginData, setLoginData] = useState({ username: '', password: '' });
  const [registerData, setRegisterData] = useState({ username: '', password: '', email: '' });
  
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
  
  const [searchTerm, setSearchTerm] = useState('');
  const [filterSeverity, setFilterSeverity] = useState('all');
  const [sortBy, setSortBy] = useState('date');

  useEffect(() => {
    if (isLoggedIn) {
      setConsultationHistory(INITIAL_CONSULTATIONS);
    }
  }, [isLoggedIn]);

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

  const generatePrediction = (problem, symptoms) => {
    const combinedText = `${problem} ${symptoms}`.toLowerCase();
    
    let bestMatch = null;
    let highestScore = 0;
    
    Object.entries(DISEASE_DATABASE).forEach(([diseaseName, diseaseInfo]) => {
      let score = 0;
      diseaseInfo.symptoms.forEach(symptom => {
        if (combinedText.includes(symptom.toLowerCase())) {
          score += 2;
        }
        // Partial matching
        const words = symptom.split(' ');
        words.forEach(word => {
          if (combinedText.includes(word.toLowerCase()) && word.length > 3) {
            score += 0.5;
          }
        });
      });
      
      if (score > highestScore) {
        highestScore = score;
        bestMatch = { name: diseaseName, info: diseaseInfo };
      }
    });

    if (bestMatch && highestScore > 1) {
      const confidence = Math.min(95, 60 + (highestScore * 8));
      return {
        diagnosis: bestMatch.name,
        confidence: `${confidence >= 80 ? 'High' : confidence >= 60 ? 'Medium' : 'Low'} (${Math.round(confidence)}%)`,
        description: bestMatch.info.description,
        otherConditions: Object.keys(DISEASE_DATABASE).filter(d => d !== bestMatch.name).slice(0, 3),
        recommendations: bestMatch.info.recommendations,
        whenToSeekHelp: 'Seek immediate medical attention if symptoms worsen, severe pain, or difficulty breathing occurs.',
        severity: bestMatch.info.severity,
        speciality: bestMatch.info.speciality
      };
    }

    return {
      diagnosis: 'General Health Concern',
      confidence: 'Medium (70%)',
      description: 'Based on symptoms provided, further medical evaluation is recommended.',
      otherConditions: ['Stress-related', 'Nutritional deficiency', 'Sleep disorder'],
      recommendations: ['Consult healthcare provider', 'Maintain healthy lifestyle', 'Monitor symptoms'],
      whenToSeekHelp: 'Seek immediate medical attention if symptoms worsen or new concerning symptoms develop.',
      severity: 'mild',
      speciality: 'General Medicine'
    };
  };

  const handleLogin = () => {
    if (loginData.username && loginData.password) {
      setIsLoggedIn(true);
      setUsername(loginData.username);
    }
  };

  const handleRegister = () => {
    if (registerData.username && registerData.password && registerData.email) {
      setIsLoggedIn(true);
      setUsername(registerData.username);
    }
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    setUsername('');
    setLoginData({ username: '', password: '' });
    setRegisterData({ username: '', password: '', email: '' });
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

  const handleSubmit = () => {
    if (!patientData.name || !patientData.age || !patientData.gender || !patientData.mainProblem) {
      alert('Please fill in all required fields');
      return;
    }
    
    setIsLoading(true);
    
    setTimeout(() => {
      const mockPrediction = generatePrediction(patientData.mainProblem, patientData.symptoms);
      
      setPrediction(mockPrediction);
      
      setConsultationHistory(prev => [{
        date: new Date().toISOString().split('T')[0],
        problem: patientData.mainProblem,
        diagnosis: mockPrediction.diagnosis,
        confidence: mockPrediction.confidence,
        severity: mockPrediction.severity
      }, ...prev]);
      
      setIsLoading(false);
    }, 1500);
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
    switch(severity) {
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
                onClick={() => setShowLogin(true)}
                className={`flex-1 py-3 font-semibold transition-all ${showLogin ? 'text-blue-600 border-b-2 border-blue-600' : 'text-gray-500 hover:text-gray-700'}`}
              >
                Login
              </button>
              <button
                onClick={() => setShowLogin(false)}
                className={`flex-1 py-3 font-semibold transition-all ${!showLogin ? 'text-blue-600 border-b-2 border-blue-600' : 'text-gray-500 hover:text-gray-700'}`}
              >
                Register
              </button>
            </div>

            {showLogin ? (
              <div className="space-y-5">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Username</label>
                  <input
                    type="text"
                    value={loginData.username}
                    onChange={(e) => setLoginData({...loginData, username: e.target.value})}
                    className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                    placeholder="Enter username"
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Password</label>
                  <input
                    type="password"
                    value={loginData.password}
                    onChange={(e) => setLoginData({...loginData, password: e.target.value})}
                    className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                    placeholder="Enter password"
                  />
                </div>
                <button onClick={handleLogin} className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white py-3 rounded-xl hover:shadow-lg transform hover:-translate-y-0.5 transition-all flex items-center justify-center gap-2 font-semibold">
                  <LogIn className="w-5 h-5" />
                  Login
                </button>
              </div>
            ) : (
              <div className="space-y-5">
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Username</label>
                  <input
                    type="text"
                    value={registerData.username}
                    onChange={(e) => setRegisterData({...registerData, username: e.target.value})}
                    className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all"
                    placeholder="Choose username"
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Email</label>
                  <input
                    type="email"
                    value={registerData.email}
                    onChange={(e) => setRegisterData({...registerData, email: e.target.value})}
                    className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all"
                    placeholder="your@email.com"
                  />
                </div>
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Password</label>
                  <input
                    type="password"
                    value={registerData.password}
                    onChange={(e) => setRegisterData({...registerData, password: e.target.value})}
                    className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all"
                    placeholder="Create password"
                  />
                </div>
                <button onClick={handleRegister} className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 text-white py-3 rounded-xl hover:shadow-lg transform hover:-translate-y-0.5 transition-all flex items-center justify-center gap-2 font-semibold">
                  <User className="w-5 h-5" />
                  Register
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
              className={`flex items-center gap-2 px-6 py-3 rounded-xl transition-all font-semibold ${
                currentView === 'consultation' 
                  ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md' 
                  : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
              }`}
            >
              <FileText className="w-5 h-5" />
              New Consultation
            </button>
            <button
              onClick={() => setCurrentView('history')}
              className={`flex items-center gap-2 px-6 py-3 rounded-xl transition-all font-semibold ${
                currentView === 'history' 
                  ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md' 
                  : 'bg-gray-100 hover:bg-gray-200 text-gray-700'
              }`}
            >
              <History className="w-5 h-5" />
              History ({consultationHistory.length})
            </button>
          </div>
        </div>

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
                    onChange={(e) => setPatientData({...patientData, name: e.target.value})}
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
                      onChange={(e) => setPatientData({...patientData, age: e.target.value})}
                      className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                      placeholder="Age"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Gender *</label>
                    <select
                      value={patientData.gender}
                      onChange={(e) => setPatientData({...patientData, gender: e.target.value})}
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
                    onChange={(e) => setPatientData({...patientData, mainProblem: e.target.value})}
                    className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all h-24 resize-none"
                    placeholder="Describe your main health concern"
                  />
                </div>

                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Additional Symptoms</label>
                  <textarea
                    value={patientData.symptoms}
                    onChange={(e) => setPatientData({...patientData, symptoms: e.target.value})}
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
                    <p className="text-sm text-gray-700">{prediction.whenToSeekHelp}</p>
                  </div>

                  {prediction.otherConditions && (
                    <div className="bg-gray-50 rounded-2xl p-5 border-2 border-gray-200">
                      <h4 className="font-bold text-gray-800 mb-3">Other Possible Conditions</h4>
                      <div className="flex flex-wrap gap-2">
                        {prediction.otherConditions.map((condition, idx) => (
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
