
import { useState, useEffect, useCallback } from "react";
import axios from "axios";
import "./History.css";

const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8002";

const FRUITS = {
  apple: "🍎 Táo",
  banana: "🍌 Chuối",
  orange: "🍊 Cam",
};

const QUALITIES = {
  fresh: "Tươi",
  rotten: "Hư hỏng",
  medium: "Trung bình",
};

const RECOMMENDATIONS = {
  fresh: "Trái cây có vẻ ngoài còn tươi.",
  rotten: "Không nên sử dụng.",
  medium: "Nên kiểm tra và sử dụng sớm.",
};

const percent = (value) =>
  `${(Number(value || 0) * 100).toFixed(2)}%`;

const formatDate = (value) =>
  new Date(value).toLocaleString("vi-VN", {
    timeZone: "Asia/Ho_Chi_Minh",
  });

function History({ mode = "history", refreshKey = 0 }) {
  const [records, setRecords] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [fruitFilter, setFruitFilter] = useState("all");
  const [qualityFilter, setQualityFilter] = useState("all");
  const [selected, setSelected] = useState(null);
  const [deleting, setDeleting] = useState(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [historyResponse, statsResponse] =
        await Promise.all([
          axios.get(`${API_URL}/api/history?limit=100`, {
            timeout: 10000,
          }),
          axios.get(`${API_URL}/api/statistics`, {
            timeout: 10000,
          }),
        ]);

      setRecords(historyResponse.data.data || []);
      setStats(statsResponse.data.data);
    } catch {
      setError("Không thể tải dữ liệu. Hãy kiểm tra Backend.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData, refreshKey]);

  const handleDelete = async (id) => {
    if (!window.confirm(`Bạn có muốn xóa kết quả #${id}?`)) {
      return;
    }

    setDeleting(id);
    setError("");

    try {
      await axios.delete(`${API_URL}/api/history/${id}`, {
        timeout: 10000,
      });

      setSelected(null);
      await loadData();
    } catch {
      setError("Không thể xóa kết quả.");
    } finally {
      setDeleting(null);
    }
  };

  const handleDetail = async (id) => {
    setError("");

    try {
      const response = await axios.get(
        `${API_URL}/api/history/${id}`,
        { timeout: 10000 }
      );

      setSelected(response.data.data);
    } catch {
      setError("Không thể tải chi tiết kết quả.");
    }
  };

  const filteredRecords = records.filter((record) => {
    const fruitMatch =
      fruitFilter === "all" ||
      record.fruit_type === fruitFilter;

    const qualityMatch =
      qualityFilter === "all" ||
      record.quality === qualityFilter;

    return fruitMatch && qualityMatch;
  });

  const freshPercent = stats?.total
    ? (stats.fresh / stats.total) * 100
    : 0;

  const rottenPercent = stats?.total
    ? (stats.rotten / stats.total) * 100
    : 0;

  return (
    <section className="history-section">
      <div className="history-heading">
        <div>
          <h2>
            {mode === "statistics"
              ? "Thống kê phân tích"
              : "Lịch sử nhận diện"}
          </h2>

          <p>Dữ liệu được lưu trữ trong PostgreSQL</p>
        </div>

        <button
          className="refresh-button"
          onClick={loadData}
          disabled={loading}
        >
          ↻ Làm mới
        </button>
      </div>

      {error && (
        <div className="error-message">{error}</div>
      )}

      {loading ? (
        <div className="history-empty">
          Đang tải dữ liệu...
        </div>
      ) : (
        <>
          {mode === "statistics" && stats && (
            <>
              <div className="history-stats">
                <div className="history-stat-card">
                  <span>Tổng lượt phân tích</span>
                  <strong>{stats.total}</strong>
                  <small>Đã lưu trong Database</small>
                </div>

                <div className="history-stat-card">
                  <span>Trái cây tươi</span>
                  <strong className="green-text">
                    {stats.fresh}
                  </strong>
                  <small>{freshPercent.toFixed(2)}%</small>
                </div>

                <div className="history-stat-card">
                  <span>Trái cây hư hỏng</span>
                  <strong className="red-text">
                    {stats.rotten}
                  </strong>
                  <small>{rottenPercent.toFixed(2)}%</small>
                </div>
              </div>

              <div className="chart-grid">
                <div className="chart-panel">
                  <h3>Phân bố chất lượng</h3>

                  <div
                    className="donut-chart"
                    style={{
                      background: stats.total
                        ? `conic-gradient(
                            #16a34a 0% ${freshPercent}%,
                            #dc2626 ${freshPercent}% ${freshPercent + rottenPercent}%,
                            #e5e7eb ${freshPercent + rottenPercent}% 100%
                          )`
                        : "#e5e7eb",
                    }}
                  >
                    <div className="donut-center">
                      <strong>{stats.total}</strong>
                      <span>Kết quả</span>
                    </div>
                  </div>

                  <div className="chart-legend">
                    <span>🟢 Tươi: {freshPercent.toFixed(1)}%</span>
                    <span>🔴 Hư: {rottenPercent.toFixed(1)}%</span>
                  </div>
                </div>

                <div className="chart-panel">
                  <h3>Thống kê theo trái cây</h3>

                  {["apple", "banana", "orange"].map((fruit) => (
                    <div className="fruit-chart-row" key={fruit}>
                      <div className="fruit-chart-label">
                        <span>{FRUITS[fruit]}</span>
                        <strong>{stats[fruit]}</strong>
                      </div>

                      <div className="fruit-chart-track">
                        <div
                          className={`fruit-chart-fill ${fruit}`}
                          style={{
                            width: `${
                              stats.total
                                ? (stats[fruit] / stats.total) * 100
                                : 0
                            }%`,
                          }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <p className="history-note">
                Thống kê dựa trên các lượt phân tích đã lưu,
                không phải độ chính xác của mô hình AI.
              </p>
            </>
          )}

          {mode === "history" && (
            <>
              <div className="history-filters">
                <select
                  value={fruitFilter}
                  onChange={(e) => setFruitFilter(e.target.value)}
                >
                  <option value="all">Tất cả trái cây</option>
                  <option value="apple">Táo</option>
                  <option value="banana">Chuối</option>
                  <option value="orange">Cam</option>
                </select>

                <select
                  value={qualityFilter}
                  onChange={(e) => setQualityFilter(e.target.value)}
                >
                  <option value="all">Tất cả chất lượng</option>
                  <option value="fresh">Tươi</option>
                  <option value="rotten">Hư hỏng</option>
                </select>

                <span>
                  {filteredRecords.length} kết quả
                </span>
              </div>

              <p className="history-note">
                Hiển thị tối đa 100 lượt phân tích gần nhất.
              </p>

              {filteredRecords.length === 0 ? (
                <div className="history-empty">
                  Không có dữ liệu phù hợp.
                </div>
              ) : (
                <div className="history-table-wrapper">
                  <table className="history-table">
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Trái cây</th>
                        <th>Chất lượng</th>
                        <th>Detection</th>
                        <th>Classification</th>
                        <th>Thời gian</th>
                        <th>Thao tác</th>
                      </tr>
                    </thead>

                    <tbody>
                      {filteredRecords.map((record) => (
                        <tr key={record.id}>
                          <td>#{record.id}</td>

                          <td>
                            {FRUITS[record.fruit_type] ||
                              record.fruit_type}
                          </td>

                          <td>
                            <span
                              className={`quality-tag ${record.quality}`}
                            >
                              {QUALITIES[record.quality] ||
                                record.quality}
                            </span>
                          </td>

                          <td>{percent(record.fruit_confidence)}</td>

                          <td>{percent(record.quality_confidence)}</td>

                          <td>{formatDate(record.created_at)}</td>

                          <td>
                            <div className="history-actions">
                              <button
                                className="detail-button"
                                onClick={() => handleDetail(record.id)}
                              >
                                Xem
                              </button>

                              <button
                                className="delete-button"
                                disabled={deleting !== null}
                                onClick={() => handleDelete(record.id)}
                              >
                                {deleting === record.id
                                  ? "Đang xóa..."
                                  : "Xóa"}
                              </button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </>
          )}
        </>
      )}

      {selected && (
        <div className="history-modal-backdrop">
          <div
            className="history-modal"
            role="dialog"
            aria-modal="true"
            aria-label="Chi tiết phân tích"
          >
            <div className="modal-heading">
              <h3>Chi tiết #{selected.id}</h3>

              <button
                className="modal-close"
                onClick={() => setSelected(null)}
                aria-label="Đóng"
              >
                ×
              </button>
            </div>

            <div className="modal-fruit">
              {FRUITS[selected.fruit_type]}
            </div>

            <div className={`quality-result ${selected.quality}`}>
              <span>Chất lượng</span>
              <strong>{QUALITIES[selected.quality]}</strong>
            </div>

            <div className="modal-info">
              <p><strong>Tên ảnh:</strong> {selected.filename}</p>

              <p>
                <strong>Detection:</strong>{" "}
                {percent(selected.fruit_confidence)}
              </p>

              <p>
                <strong>Classification:</strong>{" "}
                {percent(selected.quality_confidence)}
              </p>

              <p>
                <strong>Số đối tượng:</strong>{" "}
                {selected.detections?.length || 0}
              </p>

              <p>
                <strong>Thời gian:</strong>{" "}
                {formatDate(selected.created_at)}
              </p>

              <p>
                <strong>Khuyến nghị:</strong>{" "}
                {RECOMMENDATIONS[selected.quality] ||
                  selected.recommendation}
              </p>
            </div>

            <button
              className="analyze-button"
              onClick={() => setSelected(null)}
            >
              Đóng
            </button>
          </div>
        </div>
      )}
    </section>
  );
}

export default History;
