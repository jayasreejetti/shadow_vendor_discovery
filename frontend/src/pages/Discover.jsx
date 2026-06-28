import { useState } from "react";
import { discoverIMAP } from "../services/api";

export default function Discover() {

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [limit, setLimit] = useState(100);

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleDiscover = async () => {
    try {
      setLoading(true);

      const data = await discoverIMAP({
        host: "imap.gmail.com",
        email_id: email,
        password: password,
        limit: Number(limit),
      });

      setResult(data);
      console.log(data);

    } catch (err) {
    console.error(err);

    if (err.response) {
        console.log(err.response.data);
        alert(JSON.stringify(err.response.data));
    } 
    else {
        alert(err.message);
    }
    } 
    finally {
      setLoading(false);
    }
  };

  return (
  <div
    style={{
      minHeight: "100vh",
      background: "#f5f7fb",
      display: "flex",
      justifyContent: "center",
      alignItems: "center",
      fontFamily: "Arial",
    }}
  >
    <div
      style={{
        width: "450px",
        background: "white",
        padding: "35px",
        borderRadius: "12px",
        boxShadow: "0 8px 20px rgba(0,0,0,0.1)",
      }}
    >
      <h2
        style={{
          textAlign: "center",
          color: "#252930",
          marginBottom: "30px",
        }}
      >
        Shadow Vendor Discovery
      </h2>

      <label>Email</label>

      <input
        type="email"
        placeholder="company@gmail.com"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        style={{
          width: "100%",
          padding: "12px",
          marginTop: "8px",
          marginBottom: "20px",
          borderRadius: "8px",
          border: "1px solid #ccc",
        }}
      />

      <label>App Password</label>

      <input
        type="password"
        placeholder="Google App Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        style={{
          width: "100%",
          padding: "12px",
          marginTop: "8px",
          marginBottom: "20px",
          borderRadius: "8px",
          border: "1px solid #ccc",
        }}
      />

      <label>Scan Limit</label>

      <input
        type="number"
        value={limit}
        onChange={(e) => setLimit(e.target.value)}
        style={{
          width: "100%",
          padding: "12px",
          marginTop: "8px",
          marginBottom: "20px",
          borderRadius: "8px",
          border: "1px solid #ccc",
        }}
      />

      <button
        onClick={handleDiscover}
        style={{
          width: "100%",
          padding: "14px",
          border: "none",
          borderRadius: "8px",
          background: "#2563eb",
          color: "white",
          fontSize: "16px",
          cursor: "pointer",
        }}
      >
        {loading ? "Scanning..." : "Discover Vendors"}
      </button>

      {result && (
        <div
          style={{
            marginTop: "25px",
            padding: "15px",
            background: "#f8fafc",
            borderRadius: "10px",
          }}
        >
          <h3>Discovery Summary</h3>

          <p>Emails: {result.summary.emails_scanned}</p>
          <p>Candidates: {result.summary.candidate_vendors}</p>
          <p>Approved: {result.summary.approved_count}</p>
          <p>Shadow: {result.summary.shadow_count}</p>
          <p> High Risk: {result.summary.high_risk_count}</p>
        </div>
      )}
    </div>
  </div>
  );
}