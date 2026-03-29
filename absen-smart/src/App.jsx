import React, { useState, useEffect, useRef } from 'react';
import { verifyFace } from './services/faceService';
import { 
  Camera, 
  History, 
  UserCheck, 
  AlertTriangle, 
  CheckCircle, 
  ScanFace,
  Eye,
  ShieldCheck,
  XCircle,
  LayoutDashboard,
  LogOut,
  Users,
  Power,
  User,
  Lock,
  UserPlus,
  Image as ImageIcon
} from 'lucide-react';

export default function App() {
  const [activeTab, setActiveTab] = useState('scan');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userRole, setUserRole] = useState(''); // 'dosen' atau 'mahasiswa'
  
  // States for scanning simulation
  const [scanStatus, setScanStatus] = useState('idle'); // idle, detecting, blinking, analyzing, success, failed, spoof
  const [blinkCount, setBlinkCount] = useState(0);
  const [recognizedUser, setRecognizedUser] = useState(null);
  const videoRef = useRef(null);

  // Mock Attendance History Data
  const [attendanceLog, setAttendanceLog] = useState([
    { id: 1, name: 'Dinda Syafitri', nim: '4243250013', time: '08:00:12', status: 'Hadir', method: 'Face Recognition' },
    { id: 2, name: 'Frengki Alfredo M.', nim: '4242550003', time: '08:01:45', status: 'Hadir', method: 'Face Recognition' },
    { id: 3, name: 'Kayla Amelia Putri', nim: '4242550006', time: '08:05:30', status: 'Hadir', method: 'Face Recognition' },
  ]);

  // Start Camera (Simulation)
  useEffect(() => {
    if (activeTab === 'scan' && navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
      navigator.mediaDevices.getUserMedia({ video: true })
        .then(stream => {
          if (videoRef.current) {
            videoRef.current.srcObject = stream;
          }
        })
        .catch(err => console.error("Error accessing camera:", err));
    }
    
    // Cleanup camera on unmount or tab change
    return () => {
      if (videoRef.current && videoRef.current.srcObject) {
        const tracks = videoRef.current.srcObject.getTracks();
        tracks.forEach(track => track.stop());
      }
    };
  }, [activeTab]);

  // Simulation Logic based on Flowchart
  const startScanSimulation = async () => {
  setScanStatus('detecting');
  setBlinkCount(0);
  setRecognizedUser(null);

  try {
    // ambil gambar dari webcam
    const imageSrc = videoRef.current
      ? await captureImage()
      : null;

    if (!imageSrc) {
      alert('Gagal ambil gambar');
      return;
    }

    setScanStatus('analyzing');

    // kirim ke backend
    const result = await verifyFace(imageSrc);

    if (result.verified) {
      setScanStatus('success');

      const newUser = {
        id: Date.now(),
        name: result.student.nama,
        nim: result.student.nim,
        time: result.student.timestamp,
        status: 'Hadir',
        method: 'Face Recognition'
      };

      setRecognizedUser(newUser);
      setAttendanceLog(prev => [newUser, ...prev]);

    } else {
      setScanStatus('failed');
      alert(result.error || 'Wajah tidak dikenali');
    }

  } catch (error) {
    console.error(error);
    setScanStatus('failed');
    alert('Terjadi error saat verifikasi');
  }
};
   
  const resetScanner = () => {
    setScanStatus('idle');
    setBlinkCount(0);
    setRecognizedUser(null);
  };

  const handleLogin = (e) => {
    e.preventDefault();
    // Dummy login: jika username 'dosen', beri akses penuh. Jika tidak, anggap mahasiswa.
    const username = e.target.username.value.toLowerCase();
    if (username === 'dosen' || username === 'hermawan') {
      setUserRole('dosen');
      setActiveTab('dashboard');
    } else {
      setUserRole('mahasiswa');
      setActiveTab('scan');
    }
    setIsLoggedIn(true);
  };

  const captureImage = () => {
  const canvas = document.createElement('canvas');
  const video = videoRef.current;

  if (!video) return null;

  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;

  const ctx = canvas.getContext('2d');
  ctx.drawImage(video, 0, 0);

  return canvas.toDataURL('image/jpeg');
};

  if (!isLoggedIn) {
    return (
      <div className="min-h-screen bg-emerald-900 flex items-center justify-center p-4 font-sans">
        <div className="bg-white rounded-3xl shadow-2xl w-full max-w-md p-8">
          <div className="flex flex-col items-center mb-8">
            <div className="w-20 h-20 bg-emerald-100 rounded-full flex items-center justify-center mb-4 shadow-inner">
              <ScanFace className="text-emerald-800 w-10 h-10" />
            </div>
            <h1 className="text-2xl font-bold text-gray-800 tracking-wide">ABSEN SMART</h1>
            <p className="text-gray-500 text-sm text-center mt-2">Sistem Presensi Anti-Spoofing<br/>Universitas Negeri Medan</p>
          </div>

          <form onSubmit={handleLogin} className="space-y-5">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Username / NIM</label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <User className="h-5 w-5 text-gray-400" />
                </div>
                <input type="text" name="username" required className="pl-10 w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 transition-all outline-none" placeholder="Masukkan NIM atau 'dosen'" />
              </div>
            </div>
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Password</label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Lock className="h-5 w-5 text-gray-400" />
                </div>
                <input type="password" name="password" required className="pl-10 w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 transition-all outline-none" placeholder="••••••••" />
              </div>
            </div>
            <button type="submit" className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-3.5 px-4 rounded-xl transition-all transform hover:scale-[1.02] hover:shadow-lg mt-4">
              Masuk ke Sistem
            </button>
          </form>

          <div className="mt-6 bg-blue-50/80 p-4 rounded-xl border border-blue-100">
             <p className="text-xs text-blue-800 flex items-start space-x-2 leading-relaxed">
                <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                <span><strong>Info Demo:</strong><br/>- Ketik <strong>dosen</strong> untuk melihat fitur Admin penuh (Kelola Dataset & Dashboard).<br/>- Ketik nama/NIM bebas untuk mencoba antarmuka Mahasiswa.</span>
             </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-gray-50 font-sans">
      {/* Sidebar */}
      <aside className="w-64 bg-emerald-800 text-white flex flex-col hidden md:flex">
        <div className="p-6 flex flex-col items-center border-b border-emerald-700">
          <div className="w-16 h-16 bg-white rounded-full flex items-center justify-center mb-3 shadow-lg">
            <ScanFace className="text-emerald-800 w-10 h-10" />
          </div>
          <h1 className="text-xl font-bold tracking-wider">ABSEN SMART</h1>
          <p className="text-emerald-200 text-xs text-center mt-1">Universitas Negeri Medan</p>
        </div>
        
        <nav className="flex-1 py-6">
          <ul className="space-y-2 px-4">
            <li>
              <button 
                onClick={() => setActiveTab('scan')}
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${activeTab === 'scan' ? 'bg-emerald-700 text-white' : 'text-emerald-100 hover:bg-emerald-700/50'}`}
              >
                <Camera className="w-5 h-5" />
                <span>Pemindai Wajah</span>
              </button>
            </li>
            <li>
              <button 
                onClick={() => setActiveTab('history')}
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${activeTab === 'history' ? 'bg-emerald-700 text-white' : 'text-emerald-100 hover:bg-emerald-700/50'}`}
              >
                <History className="w-5 h-5" />
                <span>Log Kehadiran</span>
              </button>
            </li>
            {userRole === 'dosen' && (
              <>
                <li>
                  <button 
                    onClick={() => setActiveTab('dataset')}
                    className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${activeTab === 'dataset' ? 'bg-emerald-700 text-white' : 'text-emerald-100 hover:bg-emerald-700/50'}`}
                  >
                    <UserPlus className="w-5 h-5" />
                    <span>Kelola Dataset</span>
                  </button>
                </li>
                <li>
                  <button 
                    onClick={() => setActiveTab('dashboard')}
                    className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${activeTab === 'dashboard' ? 'bg-emerald-700 text-white' : 'text-emerald-100 hover:bg-emerald-700/50'}`}
                  >
                    <LayoutDashboard className="w-5 h-5" />
                    <span>Dashboard Dosen</span>
                  </button>
                </li>
              </>
            )}
          </ul>
        </nav>

        <div className="p-4 border-t border-emerald-700">
          <button 
            onClick={() => { setIsLoggedIn(false); setUserRole(''); setActiveTab('scan'); }}
            className="w-full flex items-center space-x-3 px-4 py-2 rounded-lg text-emerald-200 hover:text-white hover:bg-emerald-700/50 transition-colors"
          >
            <LogOut className="w-5 h-5" />
            <span>Keluar</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Mobile Header */}
        <header className="md:hidden bg-emerald-800 text-white p-4 flex justify-between items-center shadow-md">
          <div className="flex items-center space-x-2">
            <ScanFace className="w-6 h-6" />
            <span className="font-bold">ABSEN SMART</span>
          </div>
          <div className="flex space-x-2">
            <button onClick={() => setActiveTab('scan')} className={`p-2 rounded ${activeTab === 'scan' ? 'bg-emerald-700' : ''}`}><Camera className="w-5 h-5"/></button>
            <button onClick={() => setActiveTab('history')} className={`p-2 rounded ${activeTab === 'history' ? 'bg-emerald-700' : ''}`}><History className="w-5 h-5"/></button>
            {userRole === 'dosen' && (
              <>
                <button onClick={() => setActiveTab('dataset')} className={`p-2 rounded ${activeTab === 'dataset' ? 'bg-emerald-700' : ''}`}><UserPlus className="w-5 h-5"/></button>
                <button onClick={() => setActiveTab('dashboard')} className={`p-2 rounded ${activeTab === 'dashboard' ? 'bg-emerald-700' : ''}`}><LayoutDashboard className="w-5 h-5"/></button>
              </>
            )}
          </div>
        </header>

        {/* Content Area */}
        <div className="flex-1 overflow-auto p-4 md:p-8">
          {activeTab === 'scan' && (
            <div className="max-w-4xl mx-auto">
              <div className="mb-6">
                <h2 className="text-2xl font-bold text-gray-800">Pemindai Wajah Cerdas (SmartClass)</h2>
                <p className="text-gray-500">Arahkan wajah Anda ke kamera dan ikuti instruksi anti-spoofing.</p>
              </div>

              <div className="grid md:grid-cols-3 gap-6">
                {/* Camera Section */}
                <div className="md:col-span-2 bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden relative">
                  <div className="aspect-video bg-gray-900 relative">
                    {/* Video element placeholder */}
                    <video 
                      ref={videoRef} 
                      autoPlay 
                      playsInline 
                      muted 
                      className={`w-full h-full object-cover ${scanStatus === 'idle' ? 'opacity-50' : 'opacity-100'}`}
                    ></video>

                    {/* Scanner Overlay UI */}
                    {scanStatus === 'idle' && (
                      <div className="absolute inset-0 flex flex-col items-center justify-center text-white bg-black/40">
                        <ScanFace className="w-16 h-16 mb-4 opacity-70" />
                        <button 
                          onClick={startScanSimulation}
                          className="px-6 py-3 bg-emerald-600 hover:bg-emerald-500 rounded-full font-semibold transition-all shadow-lg transform hover:scale-105"
                        >
                          Mulai Presensi
                        </button>
                      </div>
                    )}

                    {/* Scanning Guidelines Overlay */}
                    {scanStatus !== 'idle' && scanStatus !== 'success' && scanStatus !== 'failed' && scanStatus !== 'spoof' && (
                      <div className="absolute inset-0 pointer-events-none">
                        <div className="absolute inset-0 border-4 border-emerald-500/30 rounded-lg m-8 relative">
                           {/* Scanning line animation */}
                           <div className="absolute top-0 left-0 right-0 h-1 bg-emerald-400 animate-[pulse_2s_ease-in-out_infinite] shadow-[0_0_8px_#34d399]"></div>
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Status Bar */}
                  <div className="p-4 bg-white">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        {scanStatus === 'idle' && <Camera className="text-gray-400 w-6 h-6" />}
                        {scanStatus === 'detecting' && <ScanFace className="text-blue-500 w-6 h-6 animate-pulse" />}
                        {scanStatus === 'blinking' && <Eye className="text-yellow-500 w-6 h-6 animate-pulse" />}
                        {scanStatus === 'analyzing' && <ShieldCheck className="text-purple-500 w-6 h-6 animate-pulse" />}
                        {scanStatus === 'success' && <CheckCircle className="text-emerald-500 w-6 h-6" />}
                        {(scanStatus === 'failed' || scanStatus === 'spoof') && <XCircle className="text-red-500 w-6 h-6" />}
                        
                        <div>
                          <h3 className="font-semibold text-gray-800">
                            {scanStatus === 'idle' && 'Kamera Siap'}
                            {scanStatus === 'detecting' && 'Mendeteksi Wajah (Haar Cascade)...'}
                            {scanStatus === 'blinking' && 'Liveness: Mohon Kedipkan Mata'}
                            {scanStatus === 'analyzing' && 'Menganalisis Tekstur (LBP Variance)...'}
                            {scanStatus === 'success' && 'Presensi Berhasil'}
                            {scanStatus === 'failed' && 'Wajah Tidak Dikenali'}
                            {scanStatus === 'spoof' && 'Peringatan: Spoofing Terdeteksi!'}
                          </h3>
                          <p className="text-sm text-gray-500">
                            {scanStatus === 'blinking' ? `Kedipan terdeteksi: ${blinkCount}/3` : 'Sistem deteksi cerdas aktif'}
                          </p>
                        </div>
                      </div>

                      {(scanStatus === 'success' || scanStatus === 'failed' || scanStatus === 'spoof') && (
                        <button 
                          onClick={resetScanner}
                          className="px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg text-sm font-medium transition-colors"
                        >
                          Ulangi
                        </button>
                      )}
                    </div>

                    {/* Progress Bar logic */}
                    <div className="w-full bg-gray-100 h-2 mt-4 rounded-full overflow-hidden">
                      <div className={`h-full transition-all duration-500 ${
                        scanStatus === 'idle' ? 'w-0' :
                        scanStatus === 'detecting' ? 'w-25 bg-blue-500' :
                        scanStatus === 'blinking' ? `${25 + (blinkCount * 15)}% bg-yellow-500` :
                        scanStatus === 'analyzing' ? 'w-80 bg-purple-500' :
                        scanStatus === 'success' ? 'w-full bg-emerald-500' :
                        'w-full bg-red-500'
                      }`}></div>
                    </div>
                  </div>
                </div>

                {/* Result/Instruction Sidebar */}
                <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 flex flex-col">
                  <h3 className="text-lg font-bold text-gray-800 mb-4 border-b pb-2">Hasil Verifikasi</h3>
                  
                  {scanStatus === 'idle' || scanStatus === 'detecting' || scanStatus === 'blinking' || scanStatus === 'analyzing' ? (
                     <div className="flex-1 flex flex-col items-center justify-center text-center text-gray-400">
                        <UserCheck className="w-16 h-16 mb-4 opacity-30" />
                        <p className="text-sm">Menunggu hasil pemindaian wajah...</p>
                     </div>
                  ) : scanStatus === 'success' && recognizedUser ? (
                    <div className="flex-1 flex flex-col items-center justify-center text-center animate-in fade-in zoom-in">
                      <div className="w-20 h-20 bg-emerald-100 text-emerald-600 rounded-full flex items-center justify-center mb-4">
                        <CheckCircle className="w-10 h-10" />
                      </div>
                      <h4 className="font-bold text-xl text-gray-800">{recognizedUser.name}</h4>
                      <p className="text-gray-500 font-mono mt-1">{recognizedUser.nim}</p>
                      
                      <div className="w-full mt-6 bg-gray-50 rounded-lg p-4 text-sm text-left">
                        <div className="flex justify-between mb-2">
                          <span className="text-gray-500">Waktu:</span>
                          <span className="font-medium text-gray-800">{recognizedUser.time}</span>
                        </div>
                        <div className="flex justify-between mb-2">
                          <span className="text-gray-500">Status:</span>
                          <span className="font-medium text-emerald-600">Berhasil Hadir</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-gray-500">Confidence:</span>
                          <span className="font-medium text-gray-800">89.4% (LBPH)</span>
                        </div>
                      </div>
                    </div>
                  ) : scanStatus === 'spoof' ? (
                    <div className="flex-1 flex flex-col items-center justify-center text-center animate-in fade-in zoom-in">
                      <div className="w-20 h-20 bg-red-100 text-red-600 rounded-full flex items-center justify-center mb-4">
                        <AlertTriangle className="w-10 h-10" />
                      </div>
                      <h4 className="font-bold text-lg text-red-600">Spoofing Terdeteksi!</h4>
                      <p className="text-gray-500 text-sm mt-2">Sistem mendeteksi penggunaan foto atau layar (LBP Variance &lt; 10).</p>
                    </div>
                  ) : (
                    <div className="flex-1 flex flex-col items-center justify-center text-center animate-in fade-in zoom-in">
                      <div className="w-20 h-20 bg-gray-100 text-gray-600 rounded-full flex items-center justify-center mb-4">
                        <XCircle className="w-10 h-10" />
                      </div>
                      <h4 className="font-bold text-lg text-gray-800">Wajah Tidak Dikenali</h4>
                      <p className="text-gray-500 text-sm mt-2">Pastikan wajah Anda berada di tengah bingkai dan pencahayaan cukup.</p>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {activeTab === 'history' && (
            <div className="max-w-5xl mx-auto">
              <div className="flex justify-between items-end mb-6">
                <div>
                  <h2 className="text-2xl font-bold text-gray-800">Log Kehadiran</h2>
                  <p className="text-gray-500">Rekapitulasi data kehadiran mata kuliah Pengolahan Citra Digital.</p>
                </div>
                <button className="px-4 py-2 bg-emerald-600 text-white rounded-lg text-sm font-semibold hover:bg-emerald-700 shadow-sm">
                  Export ke Excel (.xlsx)
                </button>
              </div>

              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="bg-gray-50 text-gray-600 border-b border-gray-100 text-sm">
                        <th className="py-4 px-6 font-semibold">Waktu Scan</th>
                        <th className="py-4 px-6 font-semibold">NIM</th>
                        <th className="py-4 px-6 font-semibold">Nama Mahasiswa</th>
                        <th className="py-4 px-6 font-semibold">Metode</th>
                        <th className="py-4 px-6 font-semibold">Status</th>
                      </tr>
                    </thead>
                    <tbody className="text-gray-700 text-sm">
                      {attendanceLog.map((log, index) => (
                        <tr key={log.id} className="border-b border-gray-50 hover:bg-gray-50 transition-colors">
                          <td className="py-4 px-6 font-medium">{log.time}</td>
                          <td className="py-4 px-6 font-mono text-gray-500">{log.nim}</td>
                          <td className="py-4 px-6 font-medium">{log.name}</td>
                          <td className="py-4 px-6 text-gray-500">{log.method}</td>
                          <td className="py-4 px-6">
                            <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-700">
                              {log.status}
                            </span>
                          </td>
                        </tr>
                      ))}
                      {attendanceLog.length === 0 && (
                        <tr>
                          <td colSpan="5" className="py-8 text-center text-gray-400">Belum ada data kehadiran hari ini.</td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'dashboard' && (
            <div className="max-w-5xl mx-auto animate-in fade-in">
              <div className="mb-6">
                <h2 className="text-2xl font-bold text-gray-800">Dashboard Dosen</h2>
                <p className="text-gray-500">Panel kontrol perkuliahan Pengolahan Citra Digital - Dr. Hermawan Syahputra, M.Si</p>
              </div>

              {/* Stats Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center space-x-4">
                  <div className="p-4 bg-blue-100 text-blue-600 rounded-full"><Users className="w-8 h-8"/></div>
                  <div>
                    <p className="text-sm text-gray-500 font-semibold">Total Mahasiswa</p>
                    <h3 className="text-2xl font-bold text-gray-800">40</h3>
                  </div>
                </div>
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center space-x-4">
                  <div className="p-4 bg-emerald-100 text-emerald-600 rounded-full"><UserCheck className="w-8 h-8"/></div>
                  <div>
                    <p className="text-sm text-gray-500 font-semibold">Hadir Hari Ini</p>
                    <h3 className="text-2xl font-bold text-gray-800">{attendanceLog.length}</h3>
                  </div>
                </div>
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center space-x-4">
                  <div className="p-4 bg-purple-100 text-purple-600 rounded-full"><ShieldCheck className="w-8 h-8"/></div>
                  <div>
                    <p className="text-sm text-gray-500 font-semibold">Status Sesi</p>
                    <h3 className="text-lg font-bold text-emerald-600 flex items-center mt-1">
                      <span className="w-3 h-3 bg-emerald-500 rounded-full mr-2 animate-pulse"></span> Sedang Aktif
                    </h3>
                  </div>
                </div>
              </div>

              {/* Control Panel */}
              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden mb-6">
                <div className="p-6 border-b border-gray-50 flex justify-between items-center flex-wrap gap-4">
                  <div>
                    <h3 className="text-lg font-bold text-gray-800">Kontrol Presensi Kelas</h3>
                    <p className="text-sm text-gray-500">Tutup akses kamera jika jam perkuliahan telah berakhir.</p>
                  </div>
                  <button className="flex items-center space-x-2 px-6 py-3 bg-red-100 text-red-700 hover:bg-red-200 rounded-lg font-semibold transition-colors">
                    <Power className="w-5 h-5" />
                    <span>Tutup Sesi Absensi</span>
                  </button>
                </div>
                
                <div className="p-6 bg-gray-50">
                   <h4 className="font-semibold text-gray-700 mb-4">Aksi Cepat</h4>
                   <div className="flex space-x-3">
                      <button className="px-4 py-2 bg-white border border-gray-200 shadow-sm rounded-lg text-sm font-medium hover:bg-gray-100 text-gray-700 transition-colors">Input Manual Kehadiran</button>
                      <button onClick={() => setActiveTab('dataset')} className="px-4 py-2 bg-white border border-gray-200 shadow-sm rounded-lg text-sm font-medium hover:bg-gray-100 text-gray-700 transition-colors">Kelola Dataset Wajah</button>
                   </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'dataset' && userRole === 'dosen' && (
            <div className="max-w-5xl mx-auto animate-in fade-in">
              <div className="mb-6">
                <h2 className="text-2xl font-bold text-gray-800">Manajemen Dataset Wajah</h2>
                <p className="text-gray-500">Sesuai Bab 3.2.2: Pengumpulan 20-30 citra wajah untuk training model LBPH.</p>
              </div>

              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 mb-6">
                <h3 className="text-lg font-bold text-gray-800 mb-4">Tambah Dataset Mahasiswa Baru</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">NIM Mahasiswa</label>
                      <input type="text" className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-emerald-500 focus:border-emerald-500" placeholder="Contoh: 4243250013" />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Nama Lengkap</label>
                      <input type="text" className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-emerald-500 focus:border-emerald-500" placeholder="Nama Mahasiswa" />
                    </div>
                    
                    {/* TODO: [BACKEND INTEGRATION] Panggil endpoint Python untuk trigger OpenCV merekam 30 frame */}
                    <button className="w-full flex items-center justify-center space-x-2 px-4 py-3 mt-2 bg-emerald-600 text-white rounded-xl hover:bg-emerald-700 font-semibold transition-colors shadow-sm">
                      <Camera className="w-5 h-5" />
                      <span>Mulai Ambil 30 Gambar (Grayscale)</span>
                    </button>
                  </div>
                  <div className="border-2 border-dashed border-gray-300 rounded-xl flex flex-col items-center justify-center p-6 text-gray-400 bg-gray-50/50 min-h-[200px]">
                    <ImageIcon className="w-12 h-12 mb-3 text-gray-300" />
                    <p className="text-sm text-center font-medium text-gray-500">Preview kamera akan muncul di sini.<br/>Sistem akan mengkonversi ke format Grayscale secara otomatis.</p>
                  </div>
                </div>
              </div>
              
              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="p-5 border-b border-gray-100 bg-gray-50/50 flex justify-between items-center">
                  <h3 className="font-semibold text-gray-800">Dataset Tersimpan (Ready for Training)</h3>
                  <span className="bg-emerald-100 text-emerald-800 text-xs font-bold px-3 py-1 rounded-full">4 Mahasiswa</span>
                </div>
                <div className="p-4">
                  <ul className="divide-y divide-gray-50">
                    <li className="py-4 flex justify-between items-center">
                      <div>
                        <p className="font-bold text-gray-800">Dinda Syafitri <span className="text-gray-400 font-normal ml-1">4243250013</span></p>
                        <p className="text-sm text-emerald-600 font-medium flex items-center mt-1"><CheckCircle className="w-3 h-3 mr-1"/> 30 citra grayscale</p>
                      </div>
                      <button className="text-red-500 hover:bg-red-50 px-3 py-1.5 rounded text-sm font-medium transition-colors">Hapus</button>
                    </li>
                    <li className="py-4 flex justify-between items-center">
                      <div>
                        <p className="font-bold text-gray-800">Frengki Alfredo M. <span className="text-gray-400 font-normal ml-1">4242550003</span></p>
                        <p className="text-sm text-emerald-600 font-medium flex items-center mt-1"><CheckCircle className="w-3 h-3 mr-1"/> 30 citra grayscale</p>
                      </div>
                      <button className="text-red-500 hover:bg-red-50 px-3 py-1.5 rounded text-sm font-medium transition-colors">Hapus</button>
                    </li>
                  </ul>
                  
                  {/* TODO: [BACKEND INTEGRATION] Panggil endpoint Python untuk menjalankan fungsi training model LBPH */}
                  <div className="mt-6 pt-6 border-t border-gray-100">
                    <button className="w-full py-4 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all transform hover:scale-[1.01] shadow-md flex justify-center items-center space-x-2">
                      <ShieldCheck className="w-6 h-6" />
                      <span>Mulai Training Model (LBPH) ke trainer.yml</span>
                    </button>
                    <p className="text-xs text-center text-gray-400 mt-3">Lakukan training ulang setiap kali menambahkan dataset mahasiswa baru.</p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}