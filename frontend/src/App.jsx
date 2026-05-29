import { useState } from "react";
import axios from "axios";

function App() {

  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleImageChange = (e) => {

    const file = e.target.files[0];

    setImage(file);
    setPreview(URL.createObjectURL(file));
  };

  const handleUpload = async () => {

    if (!image) {
      alert("Please choose image");
      return;
    }

    const formData = new FormData();
    formData.append("file", image);

    try {

      setLoading(true);

      const response = await axios.post(
        "http://127.0.0.1:8000/predict",
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      setResult(response.data);

    } catch (error) {

      console.error(error);
      alert("API Error");

    } finally {

      setLoading(false);
    }
  };

  return (

    <div
      style={{
        minHeight: "100vh",
        background: "#0f172a",
        color: "white",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        fontFamily: "Arial",
        padding: "20px",
      }}
    >

      <div
        style={{
          width: "450px",
          background: "#1e293b",
          padding: "30px",
          borderRadius: "20px",
          boxShadow: "0px 0px 30px rgba(0,0,0,0.4)",
        }}
      >

        <div
  style={{
    textAlign: "center",
    marginBottom: "35px",
  }}
>

  <h1
    style={{
      fontSize: "56px",
      fontWeight: "bold",
      margin: 0,
      lineHeight: 1.1,
    }}
  >
    🍎 FruitGuard AI
  </h1>

  <div
    style={{
      display: "inline-block",
      marginTop: "12px",
      padding: "10px 20px",
      background: "#334155",
      borderRadius: "999px",
      border: "1px solid #475569",
      color: "#cbd5e1",
      fontSize: "18px",
      fontWeight: "500",
      boxShadow: "0px 0px 10px rgba(255,255,255,0.05)",
    }}
  >
    AI Fruit Freshness Detection System
  </div>

</div>

        <input
          type="file"
          onChange={handleImageChange}
          style={{
            marginBottom: "20px",
            color: "white",
          }}
        />

        {
          preview && (
            <div
              style={{
                textAlign: "center",
                marginBottom: "20px",
              }}
            >

              <img
                src={preview}
                alt="preview"
                width="300"
                style={{
                  borderRadius: "15px",
                  objectFit: "cover",
                  boxShadow: "0px 0px 15px rgba(255,255,255,0.1)",
                }}
              />

            </div>
          )
        }

        <button
          onClick={handleUpload}
          style={{
            width: "100%",
            padding: "15px",
            background: "#22c55e",
            color: "white",
            border: "none",
            borderRadius: "12px",
            fontSize: "16px",
            cursor: "pointer",
            fontWeight: "bold",
          }}
        >
          Analyze Fruit
        </button>

        {
          loading && (
            <h3
              style={{
                textAlign: "center",
                marginTop: "20px",
              }}
            >
              🔍 AI Analyzing...
            </h3>
          )
        }

        {
          result && (
            <div
              style={{
                marginTop: "30px",
                background: "#334155",
                padding: "20px",
                borderRadius: "15px",
              }}
            >

              <h2
                style={{
                  marginBottom: "15px",
                }}
              >
                📊 Detection Result
              </h2>

              <p>
                <strong>🍏 Fruit Type:</strong>
                {" "}
                {result.fruit_type}
              </p>

              <p>
                <strong>✨ Quality:</strong>
                {" "}
                {result.quality}
              </p>

              <p>
                <strong>📈 Confidence:</strong>
                {" "}
                {(result.confidence * 100).toFixed(2)}%
              </p>

              <p>
                <strong>💡 Recommendation:</strong>
                {" "}
                {result.recommendation}
              </p>

            </div>
          )
        }

      </div>

    </div>
  );
}

export default App;