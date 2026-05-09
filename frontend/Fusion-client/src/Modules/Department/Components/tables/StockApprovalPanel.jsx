import React, { useEffect, useState } from "react";
import { Paper, Title, Table, Button, Group, Text, Badge } from "@mantine/core";
import { fetchStockRequests, approveStockRequest, rejectStockRequest } from "../../services/api";

export default function StockApprovalPanel() {
  const [requests, setRequests] = useState([]);

  useEffect(() => {
    loadRequests();
  }, []);

  const loadRequests = () => {
    fetchStockRequests()
      .then(res => setRequests(res.data))
      .catch(err => console.error(err));
  };

  const handleAction = (id, action) => {
    const apiCall = action === "approve" ? approveStockRequest : rejectStockRequest;
    apiCall(id).then(() => loadRequests()).catch(err => console.error("Error", err));
  };

  return (
    <Paper withBorder p="lg" radius="md" mt="md">
      <Title order={3} mb="md">Pending Stock Requests</Title>
      {requests.length === 0 ? <Text>No stock requests found.</Text> : (
        <div style={{ overflowX: "auto" }}>
          <Table highlightOnHover>
            <thead>
              <tr>
                <th>Requestor</th>
                <th>Item</th>
                <th>Quantity</th>
                <th>Status</th>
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
                    <Badge color={r.status === 'Pending' ? 'orange' : r.status === 'Approved' ? 'green' : r.status === 'Issued' ? 'blue' : 'red'}>
                      {r.status}
                    </Badge>
                  </td>
                  <td>
                    {r.status === 'Pending' && (
                      <Group spacing="xs">
                        <Button size="xs" color="green" onClick={() => handleAction(r.id, "approve")}>Approve</Button>
                        <Button size="xs" color="red" onClick={() => handleAction(r.id, "reject")}>Reject</Button>
                      </Group>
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
