import { useRef, useState } from "react";
import Webcam from "react-webcam";
import { verifyFace } from "../services/faceService";

function PemindaiWajah() {
  const webcamRef = useRef(null);
  const [loading, setLoading] = useState(false);

  const handleCapture = async () => {
    const imageSrc = webcamRef.current.getScreenshot();

    if (!imageSrc) {
      alert("Gagal ambil gambar");
      return;
    }

    setLoading(true);

    try {
      const result = await verifyFace(imageSrc);

      if (result.verified) {
        alert("Absensi berhasil!");
      } else {
        alert("Wajah tidak dikenali");
      }
    } catch (error) {
      alert("Terjadi error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>Scan Wajah</h2>

      <Webcam
        ref={webcamRef}
        screenshotFormat="image/jpeg"
        width={400}
      />

      <br />

      <button onClick={handleCapture} disabled={loading}>
        {loading ? "Memproses..." : "Absen"}
      </button>
    </div>
  );
}

export default PemindaiWajah;