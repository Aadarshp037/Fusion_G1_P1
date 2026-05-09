/**
 * components/common/DepartmentGallery.jsx
 * Displays facility images grid for a branch.
 * Refactored: API call moved to services/api.js (fetchFacilities).
 * Previously had direct fetch() inside component (Issue F13).
 */
import React, { useEffect, useState } from "react";
import PropTypes from "prop-types";
import { host } from "../../../../routes/globalRoutes";
import { fetchFacilities } from "../../services/api";

export default function DepartmentGallery({ branch }) {
  const [galleryImages, setGalleryImages] = useState([]);

  useEffect(() => {
    fetchFacilities()                              // ← service call
      .then(({ data }) => {
        const images = data
          .filter((f) => f.branch === branch)
          .map((f) => f.picture);
        setGalleryImages(images);
      })
      .catch((e) => console.error("Error fetching facility data:", e));
  }, [branch]);

  return (
    <div style={{ display: "flex", justifyContent: "center",
      alignItems: "center", width: "100%", padding: "20px" }}>
      <div style={{ width: "80%", backgroundColor: "#fff", padding: "20px",
        borderRadius: "8px", boxShadow: "0 4px 20px rgba(0,0,0,0.1)" }}>
        <h3 style={{ fontSize: "18px", color: "#000", fontWeight: "bold", marginBottom: "20px" }}>
          Department Facility Gallery
        </h3>
        <div style={{ display: "grid",
          gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))",
          gap: "20px", marginBottom: "20px" }}>
          {galleryImages.length > 0 ? (
            galleryImages.map((image, index) => (
              <div key={index} style={{ borderRadius: "8px", overflow: "hidden" }}>
                <img src={`${host}${image}`} alt={`Facility ${index + 1}`}
                  style={{ width: "100%", height: "200px",
                    objectFit: "cover", borderRadius: "8px" }} />
              </div>
            ))
          ) : (
            <p>No gallery images available.</p>
          )}
        </div>
        <div style={{ height: "1px", backgroundColor: "#000",
          width: "100%", marginBottom: "15px" }} />
      </div>
    </div>
  );
}

DepartmentGallery.propTypes = { branch: PropTypes.string.isRequired };
