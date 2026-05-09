import React, { useState, useEffect } from "react";
import { Button, Table, Title, Card } from "@mantine/core";
import axios from "axios";
import { host } from "../../services/api";

export default function DeptChangeApprovalPanel() {
    const [requests, setRequests] = useState([]);

    useEffect(() => {
        fetchRequests();
    }, []);

    const fetchRequests = () => {
        axios.get(`${host}/dep/api/department-changes/pending/`, {
            headers: { Authorization: `Token ${localStorage.getItem("authToken")}` }
        }).then(res => setRequests(res.data)).catch(console.error);
    };

    const handleAction = (id, action) => {
        axios.post(`${host}/dep/api/department-changes/${id}/${action}/`, {}, {
            headers: { Authorization: `Token ${localStorage.getItem("authToken")}` }
        }).then(() => fetchRequests()).catch(console.error);
    };

    return (
        <Card>
            <Title order={3}>Pending Department Changes</Title>
            <Table mt="md">
                <thead>
                    <tr>
                        <th>Department</th><th>Type</th><th>Requestor</th><th>Proposed Data</th><th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {requests.map(r => (
                        <tr key={r.id}>
                            <td>{r.department}</td>
                            <td>{r.change_type}</td>
                            <td>{r.requestor__user__username}</td>
                            <td>{JSON.stringify(r.proposed_data)}</td>
                            <td>
                                <Button color="green" onClick={() => handleAction(r.id, "approve")} size="xs" mr="sm">Approve</Button>
                                <Button color="red" onClick={() => handleAction(r.id, "reject")} size="xs">Reject</Button>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </Table>
        </Card>
    );
}
