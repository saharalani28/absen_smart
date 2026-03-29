import { useState } from "react";
import { startTraining } from "../services/trainingService";

function Dashboard() {
  const [training, setTraining] = useState(false);

  const handleTrain = async () => {
    try {
      setTraining(true);
      const result = await startTraining();

      if (result.success) {
        alert("Training berhasil!");
      }
    } catch (error) {
      alert("Training gagal");
    } finally {
      setTraining(false);
    }
  };

  return (
    <div>
      <h2>Dashboard</h2>

      <button onClick={handleTrain} disabled={training}>
        {training ? "Training..." : "Mulai Training"}
      </button>
    </div>
  );
}

export default Dashboard;