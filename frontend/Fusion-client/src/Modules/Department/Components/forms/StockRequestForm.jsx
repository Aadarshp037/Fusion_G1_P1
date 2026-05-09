import React, { useState, useEffect } from "react";
import { Paper, Title, Select, Grid, Button, NumberInput, Text, Group, Table, Badge, ScrollArea } from "@mantine/core";
import { fetchStockItems, createStockRequest, host } from "../../services/api";
import axios from "axios";

export default function StockRequestForm() {
  const [items, setItems] = useState([]);
  const [rawItems, setRawItems] = useState([]);
  const [myRequests, setMyRequests] = useState([]);
  const [selectedItem, setSelectedItem] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [message, setMessage] = useState(null);

  const loadAll = () => {
    fetchStockItems()
      .then(res => {
        setRawItems(res.data);
        setItems(res.data.map(i => ({ value: String(i.id), label: `${i.name} (Available: ${i.quantity})` })));
      })
      .catch(err => console.error("Error fetching items", err));
      
    axios.get(`${host}/dep/api/stock-requests/`, {
      headers: { Authorization: `Token ${localStorage.getItem("authToken")}` }
    })
      .then(res => setMyRequests(res.data))
      .catch(e => console.error("Error fetching stock requests", e));
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleSubmit = () => {
    if (!selectedItem) {
      setMessage("Please select a stock item.");
      return;
    }
    const selectedItemData = rawItems.find(i => String(i.id) === selectedItem);
    if (!selectedItemData || selectedItemData.quantity === 0) {
      setMessage("Stock isn't available for this item.");
      return;
    }
    if (quantity <= 0) {
      setMessage("Quantity must be greater than 0.");
      return;
    }
    createStockRequest({ item: selectedItem, quantity })
      .then(() => {
        setMessage("Request submitted successfully.");
        setSelectedItem(null);
        setQuantity(1);
      })
      .catch((err) => setMessage(`Error: ${JSON.stringify(err.response ? err.response.data : err.message)}`))
      .finally(() => loadAll());
  };

  return (
    <div style={{ paddingBottom: "40px" }}>
    <Paper withBorder p="xl" radius="md" style={{ maxWidth: 500, margin: "auto" }} mt="md">
      <Title order={3} align="center" mb="lg">Stock Item Request</Title>
      {message && <Text color={message.includes("Failed") ? "red" : "green"} align="center" mb="md">{message}</Text>}
      <Grid>
        <Grid.Col span={12}>
          <Select
            label="Select Item"
            placeholder="Choose an item"
            data={items}
            value={selectedItem}
            onChange={setSelectedItem}
            searchable
            required
          />
        </Grid.Col>
        <Grid.Col span={12}>
          <NumberInput
            label="Quantity"
            value={quantity}
            onChange={setQuantity}
            min={1}
            max={selectedItem ? rawItems.find(i => String(i.id) === selectedItem)?.quantity : 100}
            required
            description={selectedItem ? `Max available: ${rawItems.find(i => String(i.id) === selectedItem)?.quantity}` : ""}
          />
        </Grid.Col>
        <Grid.Col span={12}>
          <Group position="center" mt="md">
            <Button onClick={handleSubmit} fullWidth>Submit Request</Button>
          </Group>
        </Grid.Col>
      </Grid>
    </Paper>

    <Title order={3} align="center" mt="xl" mb="md">My Stock Requests Log</Title>

    <Paper withBorder p="md" radius="md" style={{ maxWidth: 800, margin: "auto" }}>
      <ScrollArea>
        <Table striped highlightOnHover>
          <thead>
            <tr>
              <th>Date</th>
              <th>Item</th>
              <th>Quantity</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {myRequests.length === 0 ? (
              <tr><td colSpan={4} style={{ textAlign: "center" }}>No stock requests found.</td></tr>
            ) : (
              myRequests.map((req) => {
                const s = req.status?.toLowerCase();
                return (
                  <tr key={req.id}>
                    <td>{new Date(req.created_at).toLocaleDateString()}</td>
                    <td>{req.item_name || req.item}</td>
                    <td>{req.quantity}</td>
                    <td>
                      <Badge color={s === "pending" ? "yellow" : s === "approved" ? "green" : s === "issued" ? "blue" : "red"}>
                        {req.status}
                      </Badge>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </Table>
      </ScrollArea>
    </Paper>

    </div>
  );
}
