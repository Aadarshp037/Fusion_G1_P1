/**
 * components/common/Faculty.jsx
 * Fetches and displays faculty table for a branch.
 * API via services/api.js. Branch normalization via utils/helpers.
 */

import React, { useState, useEffect, lazy } from "react";
import PropTypes from "prop-types";
import { Link } from "react-router-dom";
import { fetchFacultyByBranch } from "../../services/api";
import { normalizeBranchForApi } from "../../utils/helpers";

const SpecialTable = lazy(() => import("./SpecialTable"));

const columns = [
  { accessorKey: "id", header: "Faculty ID",
    cell: ({ row }) => (
      <Link to={`/eis/profile/${row.original.id}`} style={{ textDecoration: "none", color: "blue" }}>
        {row.original.id}
      </Link>
    ),
  },
  { accessorKey: "title", header: "Faculty Designation", cell: ({ row }) => row.original.title || "N/A" },
  { accessorKey: "research_interest", header: "Research Interest",
    cell: ({ row }) => row.original.research_interest || "N/A" },
  { accessorKey: "place_of_cabin", header: "Place of Cabin",
    cell: ({ row }) => row.original.place_of_cabin || "N/A" },
  { accessorKey: "orchid_id", header: "Orchid ID",
    cell: ({ row }) => row.original.orchid_id || "N/A" },
  { accessorKey: "google_scholar_link", header: "Google Scholar",
    cell: ({ row }) => row.original.google_scholar_link ? (
      <a href={row.original.google_scholar_link}
        target="_blank" rel="noopener noreferrer" style={{ textDecoration: "none", color: "blue" }}>
        {row.original.google_scholar_link}
      </a>
    ) : "N/A",
  },
  { accessorKey: "highest_qualification", header: "Qualification",
    cell: ({ row }) => row.original.highest_qualification || "N/A" },
];

export default function Faculty({ branch }) {
  const [facultyData, setFacultyData] = useState([]);
  const normalizedBranch = normalizeBranchForApi(branch);   // ← helper, not inline if

  useEffect(() => {
    fetchFacultyByBranch(normalizedBranch)                   // ← service call
      .then(({ data }) => setFacultyData(data))
      .catch((e) => console.error("Error fetching faculty:", e));
  }, [normalizedBranch]);

  return (
    <div style={{ overflowX: "auto", width: "100%", marginTop: "10px" }}>
      <SpecialTable
        title={`Faculties in ${branch} Department`}
        columns={columns}
        data={facultyData}
        rowOptions={["10", "20", "30"]}
      />
    </div>
  );
}

Faculty.propTypes = { branch: PropTypes.string.isRequired };
