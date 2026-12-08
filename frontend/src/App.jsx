import { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";
import History from "./History";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8002";

const FRUITS = {
  apple: { name: "Táo", icon: "🍎" },
  banana: { name: "Chuối", icon: "🍌" },
  orange: { name: "Cam", icon: "🍊" },
  unknown: { name: "Không xác định", icon: "❔" },
};

const QUALITIES = {
  fresh: "Tươi",
  rotten: "Hư hỏng",
  medium: "Trung bình",
  unknown: "Không xác định",
};

const RECOMMENDATIONS = {
  fresh: "Trái cây có vẻ ngoài còn tươi. Hãy kiểm tra thêm trước khi sử dụng.",
  rotten: "Trái cây có dấu hiệu hư hỏng. Không nên sử dụng.",
  medium: "Nên kiểm tra kỹ và sử dụng sớm.",
  unknown: "Vui lòng thử lại với hình ảnh trái cây rõ nét hơn.",
};

function ConfidenceBar({ label, value }) {
  const percent = Math.min(
    100,
    Math.max(0, Number(value || 0) * 100)
  );

  return (
    <div className="confidence">
      <div className="confidence-heading">
        <span>{label}</span>
        <strong>{percent.toFixed(2)}%</strong>
      </div>

      <div className="progress-track">
        <div
          className="progress-fill"
          style={{ width: `${percent}%` }}
        />
      </div>
    </div>
  );
}

function App() {
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [dimensions, setDimensions] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [online, setOnline] = useState(null);
  const [activeTab, setActiveTab] = useState("predict");
  const [refreshKey, setRefreshKey] = useState(0);

  // Kiểm tra trạng thái Backend
  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await axios.get(
          `${API_URL}/api/health`,
          { timeout: 5000 }
        );

        setOnline(response.data.status === "ok");
      } catch {
        setOnline(false);
      }
    };

    checkHealth();

    const timer = setInterval(checkHealth, 15000);

    return () => clearInterval(timer);
  }, []);

  // Giải phóng URL ảnh khi không còn sử dụng
  useEffect(() => {
    return () => {
      if (preview) {
        URL.revokeObjectURL(preview);
      }
    };
  }, [preview]);

  const handleImageChange = (event) => {
    const file = event.target.files?.[0];

    if (!file) return;

    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setError("Vui lòng chọn ảnh JPG, PNG hoặc WEBP.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("Dung lượng ảnh không được vượt quá 10 MB.");
      return;
    }

    setImage(file);
    setPreview(URL.createObjectURL(file));
    setDimensions(null);
    setResult(null);
    setError("");
  };

  const handleUpload = async () => {
    if (!image || loading) return;

    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("file", image);

    try {
      const response = await axios.post(
        `${API_URL}/predict`,
        formData,
        { timeout: 120000 }
      );

      setResult(response.data);
      if (response.data.success) {
        setRefreshKey((previous) => previous + 1);
      }
    } catch (err) {
      console.error(err);

      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : err.response
            ? `Backend trả về lỗi HTTP ${err.response.status}.`
            : "Không thể kết nối Backend. Hãy kiểm tra FastAPI."
      );
    } finally {
      setLoading(false);
    }
  };

  const fruit = FRUITS[result?.fruit_type] || FRUITS.unknown;
  const quality = result?.quality || "unknown";

  return (
    <div className="app">

      {/* HEADER */}
      <header className="header">
        <div className="brand">
          <div className="brand-icon">🌿</div>

          <div>
            <h1>FruitGuard AI</h1>
            <p>Intelligent Fruit Quality System</p>
          </div>
        </div>

        <div className={`server-status ${online ? "online" : "offline"}`}>
          <span className="status-dot" />
          {online === null
            ? "Đang kết nối"
            : online
              ? "Backend Online"
              : "Backend Offline"}
        </div>
      </header>

      <main className="container">
        <nav className="app-navigation">
          <button
            className={activeTab === "predict" ? "active" : ""}
            onClick={() => setActiveTab("predict")}
        >
          📷 Phân tích AI
        </button>

        <button
          className={activeTab === "history" ? "active" : ""}
          onClick={() => setActiveTab("history")}
        >
          📋 Lịch sử
        </button>

        <button
          className={activeTab === "statistics" ? "active" : ""}
          onClick={() => setActiveTab("statistics")}
        >
          📊 Thống kê
        </button>
      </nav>

      <div hidden={activeTab !== "predict"}>

        {/* GIỚI THIỆU */}
        <section className="hero">
          <span className="eyebrow">AI COMPUTER VISION</span>

          <h2>Nhận diện và đánh giá chất lượng trái cây</h2>

          <p>
            Phân tích hình ảnh bằng công nghệ trí tuệ nhân tạo
            để nhận diện loại trái cây và tình trạng chất lượng.
          </p>
        </section>

        {/* THÔNG TIN HỆ THỐNG */}
        <section className="stats">
          <div className="stat-card">
            <span>Loại trái cây hỗ trợ</span>
            <strong>03</strong>
            <small>Táo · Chuối · Cam</small>
          </div>

          <div className="stat-card">
            <span>Mức chất lượng</span>
            <strong>02</strong>
            <small>Fresh · Rotten</small>
          </div>

          <div className="stat-card">
            <span>Công nghệ nhận diện</span>
            <strong>YOLOv8</strong>
            <small>Custom Detection + Classification</small>
          </div>
        </section>

        <section className="dashboard">

          {/* KHU VỰC UPLOAD */}
          <div className="panel">
            <div className="panel-heading">
              <h3>01. Hình ảnh phân tích</h3>
              <p>Tải lên hình ảnh trái cây cần kiểm tra.</p>
            </div>

            <div className="upload-area">
              {preview ? (
                <div className="image-wrapper">
                  <img
                    src={preview}
                    alt="Trái cây cần phân tích"
                    onLoad={(event) => {
                      setDimensions({
                        width: event.currentTarget.naturalWidth,
                        height: event.currentTarget.naturalHeight,
                      });
                    }}
                  />

                  {/* BOUNDING BOX */}
                  {dimensions && result?.detections && (
                    <svg
                      className="bounding-overlay"
                      viewBox={`0 0 ${dimensions.width} ${dimensions.height}`}
                    >
                      {result.detections.map((item, index) => {
                        const [x1, y1, x2, y2] = item.bbox;

                        return (
                          <g key={index}>
                            <rect
                              x={x1}
                              y={y1}
                              width={x2 - x1}
                              height={y2 - y1}
                              fill="none"
                              stroke="#22c55e"
                              strokeWidth="2"
                              vectorEffect="non-scaling-stroke"
                            />

                            <text
                              x={x1 + 3}
                              y={Math.max(14, y1 - 5)}
                              fill="#22c55e"
                              stroke="#10251a"
                              strokeWidth="0.6"
                              paintOrder="stroke"
                              fontSize={Math.max(
                                12,
                                dimensions.width * 0.025
                              )}
                              fontWeight="bold"
                            >
                              {item.fruit_type}{" "}
                              {(item.confidence * 100).toFixed(1)}%
                            </text>
                          </g>
                        );
                      })}
                    </svg>
                  )}
                </div>
              ) : (
                <div className="upload-placeholder">
                  <span className="upload-icon">📷</span>
                  <h4>Chưa có hình ảnh</h4>
                  <p>Chọn ảnh JPG, PNG hoặc WEBP</p>
                  <small>Tối đa 10 MB</small>
                </div>
              )}
            </div>

            <label className={`file-button ${loading ? "disabled" : ""}`}>
              📁 {image ? "Thay đổi hình ảnh" : "Chọn hình ảnh"}

              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={handleImageChange}
                disabled={loading}
                hidden
              />
            </label>

            {image && (
              <p className="filename">{image.name}</p>
            )}

            <button
              className="analyze-button"
              onClick={handleUpload}
              disabled={!image || loading}
            >
              {loading
                ? "Đang phân tích hình ảnh..."
                : "✦ Phân tích bằng AI"}
            </button>

            {loading && (
              <div className="loading-bar">
                <div />
              </div>
            )}

            {error && (
              <div className="error-message" role="alert">
                {error}
              </div>
            )}
          </div>

          {/* KHU VỰC KẾT QUẢ */}
          <div className="panel">
            <div className="panel-heading">
              <h3>02. Kết quả phân tích</h3>
              <p>Kết quả nhận diện từ hệ thống AI.</p>
            </div>

            {!result ? (
              <div className="empty-result">
                <span>📊</span>
                <h4>Chưa có kết quả</h4>
                <p>
                  Tải ảnh và nhấn phân tích để xem kết quả.
                </p>
              </div>
            ) : !result.success ? (
              <div className="empty-result">
                <span>🔍</span>
                <h4>Không nhận diện được trái cây</h4>
                <p>{RECOMMENDATIONS.unknown}</p>
              </div>
            ) : (
              <div className="result-content">

                <div className="fruit-result">
                  <span className="fruit-icon">{fruit.icon}</span>

                  <div>
                    <small>Loại trái cây</small>
                    <h2>{fruit.name}</h2>
                    <span>{result.fruit_type}</span>
                  </div>
                </div>

                <div className={`quality-result ${quality}`}>
                  <span>Chất lượng trái cây</span>
                  <strong>
                    {QUALITIES[quality] || "Không xác định"}
                  </strong>
                </div>

                <ConfidenceBar
                  label="Độ tin cậy nhận diện"
                  value={result.fruit_confidence}
                />

                <ConfidenceBar
                  label="Độ tin cậy chất lượng"
                  value={result.confidence}
                />

                <div className="detection-count">
                  <span>Số đối tượng phát hiện</span>
                  <strong>{result.detections?.length || 0}</strong>
                </div>

                <div className={`recommendation ${quality}`}>
                  <h4>💡 Khuyến nghị</h4>
                  <p>
                    {RECOMMENDATIONS[quality] ||
                      RECOMMENDATIONS.unknown}
                  </p>
                </div>

                <p className="disclaimer">
                  Kết quả AI dựa trên đặc điểm hình ảnh,
                  không thay thế việc kiểm tra an toàn thực phẩm.
                  Chất lượng hiển thị áp dụng cho đối tượng
                  có độ tin cậy nhận diện cao nhất.
                </p>
              </div>
            )}
          </div>
        </section>

        {/* QUY TRÌNH AI */}
        <section className="pipeline">
          <h3>Quy trình xử lý AI</h3>

          <div className="pipeline-flow">
            <div>📷<span>Ảnh đầu vào</span></div>
            <b>→</b>
            <div>🎯<span>YOLO Detection</span></div>
            <b>→</b>
            <div>✂️<span>Crop Bounding Box</span></div>
            <b>→</b>
            <div>🧠<span>Classification</span></div>
            <b>→</b>
            <div>📊<span>Kết quả</span></div>
          </div>
        </section>
        </div>

        {activeTab !== "predict" && (
          <History
            mode={activeTab}
            refreshKey={refreshKey}
          />
        )}
      </main>

      <footer>
        <strong>FruitGuard AI</strong>
        <p>YOLOv8 · FastAPI · React · Computer Vision</p>
        <small>Đồ án tốt nghiệp — Hệ thống AI đánh giá chất lượng trái cây</small>
      </footer>
    </div>
  );
}

export default App;
