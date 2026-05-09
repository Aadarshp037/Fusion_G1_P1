import React, { useEffect, useState } from "react";
import PropTypes from "prop-types";
import {
  IconMessageReport, IconCheck, IconClock, IconChartBar,
} from "@tabler/icons-react";
import {
  Container, Title, Grid, Card, Text, Loader, Table,
  Notification, Stack, Badge, Group, Button, Paper, Divider,
} from "@mantine/core";
import { fetchFeedback, resolveFeedback } from "../../services/api";

export default function ViewFeedback({ branch, role }) {
  const [data,           setData]           = useState([]);
  const [loading,        setLoading]        = useState(true);
  const [errorMessage,   setErrorMessage]   = useState("");

  useEffect(() => {
    fetchFeedback()
      .then(({ data: all }) => {
        // Strict filtering by branch (department isolation)
        const filtered = all.filter((item) => item.department === branch || !branch);
        setData(filtered);
      })
      .catch((err) => {
        setErrorMessage(err.response?.data?.detail || "Error fetching feedback from server.");
      })
      .finally(() => setLoading(false));
  }, [branch]);

  const handleResolve = (id) => {
    resolveFeedback(id)
      .then(() => {
        setData(prev => prev.map(f => f.id === id ? { ...f, status: 'Resolved' } : f));
      })
      .catch(err => console.error("Error resolving feedback", err));
  };

  if (loading)
    return <Container size="sm" py="xl" style={{ textAlign: "center" }}><Loader size="xl" variant="dots" /></Container>;

  const total = data.length;
  const resolved = data.filter(f => f.status === 'Resolved' || f.status === 'resolved').length;
  const pending = total - resolved;

  return (
    <Container size="lg" py="xl">
      {errorMessage && (
        <Notification color="red" title="Error" mb="md" onClose={() => setErrorMessage("")}>{errorMessage}</Notification>
      )}

      <Group position="apart" mb="xl" align="flex-end">
        <Stack spacing={4}>
          <Title order={2} style={{ color: "#1A1B1E", fontWeight: 700 }}>
            {branch && branch !== "Unknown" ? `${branch} Department Feedback` : "Department Feedback Overview"}
          </Title>
          <Text size="sm" c="dimmed">Institute Resource Planning — Feedback Management System</Text>
        </Stack>
        
        <Group spacing="lg">
           <Paper withBorder p="xs" px="md" radius="md">
              <Group spacing="xs">
                <IconChartBar size={18} color="#228be6" />
                <div>
                  <Text size="xs" color="dimmed" transform="uppercase" weight={700}>Total Received</Text>
                  <Text weight={700} size="xl">{total}</Text>
                </div>
              </Group>
           </Paper>
           <Paper withBorder p="xs" px="md" radius="md">
              <Group spacing="xs">
                <IconCheck size={18} color="#40c057" />
                <div>
                  <Text size="xs" color="dimmed" transform="uppercase" weight={700}>Resolved</Text>
                  <Text weight={700} size="xl" color="green">{resolved}</Text>
                </div>
              </Group>
           </Paper>
        </Group>
      </Group>

      <Divider mb="xl" label="Feedback Logs" labelPosition="center" />

      {data.length === 0 ? (
        <Paper p="xl" withBorder style={{ textAlign: 'center', backgroundColor: '#f9f9f9', borderRadius: '12px' }}>
           <Text c="dimmed">No feedback records found for this department.</Text>
        </Paper>
      ) : (
        <Paper withBorder radius="md" p="md" shadow="sm">
          <div style={{ overflowX: "auto" }}>
            <Table highlightOnHover verticalSpacing="md" horizontalSpacing="lg">
              <thead style={{ backgroundColor: "#f8f9fa" }}>
                <tr>
                  <th style={{ borderRadius: '8px 0 0 0' }}>Date</th>
                  <th>Student Info</th>
                  <th>Rating</th>
                  <th style={{ width: '40%' }}>Feedback Remark</th>
                  <th>Status</th>
                  <th style={{ textAlign: 'right', borderRadius: '0 8px 0 0' }}>Action</th>
                </tr>
              </thead>
              <tbody>
                {data.map((feedback) => (
                  <tr key={feedback.id}>
                    <td>
                      <Text size="sm">{feedback.created_at ? new Date(feedback.created_at).toLocaleDateString() : 'N/A'}</Text>
                    </td>
                    <td>
                      <Stack spacing={0}>
                        <Text size="sm" weight={600}>{feedback.student_name || "Anonymous"}</Text>
                        <Text size="xs" color="dimmed">
                          {feedback.student_type ? `${feedback.student_type.charAt(0).toUpperCase() + feedback.student_type.slice(1)} Profile` : "Student Profile"}
                        </Text>
                      </Stack>
                    </td>
                    <td>
                      <Badge color="blue" variant="light" size="sm">
                        {feedback.rating} / 5
                      </Badge>
                    </td>
                    <td>
                      <Text size="sm" style={{ whiteSpace: 'normal', lineHeight: 1.5 }}>
                        {feedback.remark}
                      </Text>
                    </td>
                    <td>
                      <Badge 
                        variant="dot" 
                        color={feedback.status === 'Resolved' ? 'green' : 'orange'}
                        leftSection={feedback.status === 'Resolved' ? <IconCheck size={10} /> : <IconClock size={10} />}
                      >
                        {feedback.status || 'Pending'}
                      </Badge>
                    </td>
                    <td style={{ textAlign: 'right' }}>
                      {feedback.status !== 'Resolved' && role && ['hod', 'dept_admin'].includes(role.toLowerCase()) ? (
                        <Button 
                          variant="light" 
                          color="blue" 
                          size="xs" 
                          onClick={() => handleResolve(feedback.id)}
                          leftSection={<IconCheck size={14} />}
                        >
                          Mark Resolved
                        </Button>
                      ) : feedback.status === 'Resolved' ? (
                        <Text size="xs" color="green" weight={600}>Resolved</Text>
                      ) : (
                        <Text size="xs" color="dimmed">—</Text>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
        </Paper>
      )}
    </Container>
  );
}

ViewFeedback.propTypes = { branch: PropTypes.string.isRequired };
