import React, { useEffect, useState } from "react";
import { Paper, Title, Table, Button, Text, Badge } from "@mantine/core";
import { fetchStockRequests, issueStockRequest } from "../../services/api";

export default function StockIssuancePanel() {
  const [requests, setRequests] = useState([]);

  useEffect(() => {
    loadRequests();
  }, []);

  const loadRequests = () => {
    fetchStockRequests()
      .then(res => {
        // Filter out only Approved requests to issue, or Issued to view
        const approvedOrIssued = res.data.filter(r => r.status === 'Approved' || r.status === 'Issued');
        setRequests(approvedOrIssued);
      })
      .catch(err => console.error(err));
  };

  const handleIssue = (id) => {
    issueStockRequest(id)
      .then(() => loadRequests())
      .catch(err => console.error("Error issuing stock", err));
  };

  return (
    <Paper withBorder p="lg" radius="md" mt="md">
      <Title order={3} mb="md">Stock Issuance (Dept Admin)</Title>
      {requests.length === 0 ? <Text>No approved stock requests available.</Text> : (
        <div style={{ overflowX: "auto" }}>
          <Table highlightOnHover>
            <thead>
              <tr>
                <th>Requestor</th>
                <th>Item</th>
                <th>Quantity</th>
                <th>Status</th>
                <th>Issued At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {requests.map((r) => (
                <tr key={r.id}>
                  <td>{r.requestor_name || "Unknown"}</td>
                  <td>{r.item_name || r.item}</td>
                  <td>{r.quantity}</td>
                  <td>
                    <Badge color={r.status === 'Issued' ? 'blue' : 'green'}>
                      {r.status}
                    </Badge>
                  </td>
                  <td>{r.issued_at ? new Date(r.issued_at).toLocaleString() : "-"}</td>
                  <td>
                    {r.status === 'Approved' && (
                      <Button size="xs" color="blue" onClick={() => handleIssue(r.id)}>Issue</Button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      )}
    </Paper>
  );
}
