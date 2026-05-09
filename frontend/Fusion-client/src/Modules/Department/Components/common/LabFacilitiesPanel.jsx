/**
 * components/common/LabFacilitiesPanel.jsx
 * DEPT-UC-011 — View Department Resources (BR-DEPT-012)
 * Shows:
 *  1. Lab & Facilities inventory for the user's department (read-only)
 *  2. My Issued Stock — faculty's own issued stock requests
 */
import React, { useEffect, useState } from "react";
import {
  Title, Text, Table, Badge, Loader, Stack,
  Card, Group, Divider, Alert,
} from "@mantine/core";
import { fetchLabs, fetchFacilities, fetchMyIssuedStock, fetchStockItems } from "../../services/api";

export default function LabFacilitiesPanel({ branch }) {
  const [labs,       setLabs]       = useState([]);
  const [facs,       setFacs]       = useState([]);
  const [issued,     setIssued]     = useState([]);
  const [stockItems, setStockItems] = useState([]);
  const [loading,    setLoading]    = useState(true);
  const [error,      setError]      = useState("");

  useEffect(() => {
    Promise.all([
      fetchLabs().catch(() => ({ data: [] })),
      fetchFacilities().catch(() => ({ data: [] })),
      fetchMyIssuedStock(branch).catch(() => ({ data: [] })),
      fetchStockItems().catch(() => ({ data: [] })),
    ]).then(([labRes, facRes, issRes, stockRes]) => {
      setLabs(labRes.data);
      setFacs(facRes.data);
      setIssued(issRes.data);
      setStockItems(stockRes.data);
    }).catch(() => setError("Failed to load lab/stock data."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Loader mt="xl" />;

  return (
    <Stack spacing="xl" mt="md">
      {error && <Alert color="red">{error}</Alert>}

      {/* ── Section 1: Available Inventory ───────────────── */}
      <div>
        <Title order={3} mb="sm" c="blue.7">{branch?.toUpperCase() || "Department"} Lab Stock</Title>
        {stockItems.length === 0 ? (
          <Text c="dimmed">No stock items found.</Text>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <Table highlightOnHover withBorder withColumnBorders verticalSpacing="sm">
              <thead style={{ background: "#f8f9fa" }}>
                <tr>
                  <th>Product / Item Name</th>
                  <th>Current Total Stock</th>
                </tr>
              </thead>
              <tbody>
                {stockItems.map((item) => (
                  <tr key={item.id}>
                    <td><Text weight={500}>{item.name}</Text></td>
                    <td>
                      <Badge size="lg" variant="light" color={item.quantity > 0 ? "blue" : "red"}>
                        {item.quantity}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
        )}
      </div>

      <Divider />

      {/* ── Section 2: Department Stock History ─────────── */}
      <div>
        <Title order={4} mb="sm" c="blue.7">{branch || "Department"} Stock History Log</Title>
        {issued.length === 0 ? (
          <Text c="dimmed">No history recorded.</Text>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <Table highlightOnHover withBorder withColumnBorders verticalSpacing="sm">
              <thead style={{ background: "#f8f9fa" }}>
                <tr>
                  <th>Requestor</th>
                  <th>Item</th>
                  <th>Qty</th>
                  <th>Requested On</th>
                  <th>Status</th>
                  <th>Issued At</th>
                </tr>
              </thead>
              <tbody>
                {issued.map((r) => (
                  <tr key={r.id}>
                    <td><Text weight={500}>{r.requestor_name || r.requestor}</Text></td>
                    <td>{r.item_name || r.item}</td>
                    <td>{r.quantity}</td>
                    <td>{new Date(r.created_at).toLocaleDateString()}</td>
                    <td>
                      <Badge 
                        color={
                          r.status === 'issued' ? 'green' : 
                          r.status === 'approved' ? 'blue' : 
                          r.status === 'rejected' ? 'red' : 'yellow'
                        }
                      >
                        {r.status.toUpperCase()}
                      </Badge>
                    </td>
                    <td>{r.issued_at ? new Date(r.issued_at).toLocaleString() : "—"}</td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
        )}
      </div>

    </Stack>

  );
}
