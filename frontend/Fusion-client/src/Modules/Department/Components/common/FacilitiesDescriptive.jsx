/**
 * components/common/FacilitiesDescriptive.jsx
 * Shows dynamic contact info and facilities cards for a branch.
 */
import React, { useEffect, useState } from "react";
import PropTypes from "prop-types";
import { Phone, Envelope, Eye } from "@phosphor-icons/react";
import { host } from "../../../../routes/globalRoutes";
import { fetchDepartmentInfo, fetchFacilities } from "../../services/api";

export default function FacilitiesDescriptive({ branch }) {
  const [data,       setData]       = useState({ phone_number: "", email: "" });
  const [facilities, setFacilities] = useState([]);
  const [loading,    setLoading]    = useState(true);

  useEffect(() => {
    loadData();
  }, [branch]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [infoRes, facRes] = await Promise.all([
        fetchDepartmentInfo(),
        fetchFacilities()
      ]);
      
      if (infoRes.data) {
        const infoList = Array.isArray(infoRes.data) ? infoRes.data : [infoRes.data];
        const info = infoList.find(i => i.department_name === branch) || infoList[0];
        setData({ 
          phone_number: info?.phone_number || "NA", 
          email: info?.email || "NA" 
        });
      }

      if (facRes.data) {
        setFacilities(facRes.data.filter((f) => f.branch === branch));
      }
    } catch (e) {
      console.error("Error loading facilities info:", e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", width: "100%", padding: "20px" }}>
      {/* Contact */}
      <div style={{ width: "100%", backgroundColor: "#fff", padding: "20px", borderRadius: "12px",
        boxShadow: "0 6px 20px rgba(0,0,0,0.05)", marginBottom: "30px", border: "1px solid #eee",
        display: "flex", justifyContent: "space-around", alignItems: "center" }}>
        <div style={{ display: "flex", alignItems: "center" }}>
          <Phone weight="fill" style={{ fontSize: "24px", color: "#28a745", marginRight: "10px" }} />
          <p style={{ fontSize: "18px", color: "#333", fontWeight: "600", margin: 0 }}>{data.phone_number}</p>
        </div>
        <div style={{ display: "flex", alignItems: "center" }}>
          <Envelope weight="fill" style={{ fontSize: "24px", color: "#007bff", marginRight: "10px" }} />
          <p style={{ fontSize: "18px", color: "#333", fontWeight: "600", margin: 0 }}>{data.email}</p>
        </div>
      </div>

      {/* Facilities */}
      <div style={{ width: "100%" }}>
        <h3 style={{ marginBottom: "20px", fontSize: "22px", color: "#222", fontWeight: "700" }}>
          Department Facilities
        </h3>
        <div style={{ display: "flex", overflowX: "auto", gap: "24px", paddingBottom: "1.5rem" }}>
          {facilities.length === 0 ? (
            <p style={{ color: "#888", fontStyle: "italic" }}>No facilities listed yet.</p>
          ) : facilities.map((facility) => (
            <div key={facility.id} style={{ minWidth: "280px", flexShrink: 0, backgroundColor: "#fff",
              border: "1px solid #eee", borderRadius: "12px",
              boxShadow: "0 4px 12px rgba(0,0,0,0.08)", padding: "16px", position: "relative" }}>
              <img src={`${host}${facility.picture}`} alt={facility.name}
                style={{ width: "100%", height: "180px", objectFit: "cover",
                  borderRadius: "8px", marginBottom: "12px" }} />
              <button onClick={() => window.open(`${host}${facility.picture}`, "_blank")}
                style={{ position: "absolute", top: "24px", right: "24px",
                  backgroundColor: "rgba(255,255,255,0.85)", border: "none",
                  borderRadius: "50%", padding: "6px", display: "flex",
                  color: "#007bff", cursor: "pointer", boxShadow: "0 2px 4px rgba(0,0,0,0.2)" }} title="View Image">
                <Eye size={20} />
              </button>
              <h4 style={{ margin: "0 0 4px", fontSize: "18px", color: "#222", fontWeight: "600" }}>
                {facility.name}
              </h4>
              <p style={{ margin: 0, fontSize: "14px", color: "#666" }}>Location: {facility.location}</p>
              <p style={{ margin: "2px 0 0", fontSize: "14px", color: "#666" }}>Quantity: {facility.amount}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

FacilitiesDescriptive.propTypes = { branch: PropTypes.string.isRequired };
