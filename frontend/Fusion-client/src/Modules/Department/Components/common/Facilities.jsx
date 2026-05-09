/**
 * components/common/Facilities.jsx
 * Displays labs for a branch. 
 * DEPT-UC-010 — Allows Dept Admin to propose changes to contact info.
 */
import React, { useState, useEffect } from "react";
import PropTypes from "prop-types";
import {
  Button, Paper, Text, Container, Loader, Box,
  Grid, Card, Title, Group, Badge, Divider, Center, Stack, Modal, TextInput, Alert
} from "@mantine/core";
import { IconMapPin, IconUsers, IconBuilding } from "@tabler/icons-react";
import { PencilSimple, Info } from "@phosphor-icons/react";
import FacilitiesDescriptive from "./FacilitiesDescriptive";
import { fetchLabs, submitDeptChangeRequest, fetchDepartmentInfo } from "../../services/api";

export default function Facilities({ branch, roles }) {
  const [labs,      setLabs]      = useState([]);
  const [loading,   setLoading]   = useState(true);
  const [infoOpen,  setInfoOpen]  = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [message,   setMessage]   = useState("");
  
  const [form, setForm] = useState({ phone_number: "", email: "" });
  const isDeptAdmin = roles && roles.includes("dept_admin");

  useEffect(() => {
    loadData();
  }, [branch]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [labRes, infoRes] = await Promise.all([
        fetchLabs(),
        fetchDepartmentInfo()
      ]);
      setLabs(labRes.data);
      if (infoRes.data) {
        const info = Array.isArray(infoRes.data) ? infoRes.data[0] : infoRes.data;
        if (info) setForm({ 
            phone_number: String(info.phone_number || ""), 
            email: info.email || "" 
        });
      }
    } catch (e) {
      console.error("Error fetching labs info:", e);
    } finally {
      setLoading(false);
    }
  };

  const handleEditSubmit = async () => {
    setSubmitting(true);
    setMessage("");
    try {
      await submitDeptChangeRequest({
        change_type: "information",
        proposed_data: form
      });
      setMessage("Change request submitted to HOD!");
      setTimeout(() => setInfoOpen(false), 2000);
    } catch (err) {
      alert("Failed to submit request.");
    } finally {
      setSubmitting(false);
    }
  };

  const filteredLabs = labs.filter((lab) => lab.department === branch);

  return (
    <Container size="lg" p="md">
      <Box>
        <FacilitiesDescriptive branch={branch} roles={roles} />
        <Group position="apart" mt="md" mb="md">
          <Title order={3} color="blue.7">Department Labs</Title>
          {isDeptAdmin && (
            <Button 
              variant="outline" 
              onClick={() => setInfoOpen(true)}
              leftIcon={<PencilSimple size={16} />}
            >
              Propose Contact Change
            </Button>
          )}
        </Group>

        <Paper shadow="sm" p="xl" radius="lg" withBorder>
          {loading ? (
            <Center><Loader size="lg" /></Center>
          ) : filteredLabs.length === 0 ? (
            <Text align="center" color="dimmed" size="lg">No labs available.</Text>
          ) : (
            <Grid gutter="xl">
              {filteredLabs.map((lab) => (
                <Grid.Col key={lab.id} span={{ base: 12, sm: 6, md: 4 }}>
                  <Card shadow="md" padding="xl" radius="md" withBorder>
                    <Group mb="md" align="center" spacing="sm">
                      <IconBuilding size={28} />
                      <Text size="lg" weight={600}>{lab.name}</Text>
                    </Group>
                    <Divider my="md" />
                    <Group position="apart" mb="sm">
                      <Group spacing="xs"><IconUsers size={20} /><Text size="md" weight={500}>Capacity:</Text></Group>
                      <Badge color="blue" variant="light" size="lg">{lab.capacity}</Badge>
                    </Group>
                    <Group position="apart">
                      <Group spacing="xs"><IconMapPin size={20} /><Text size="md" weight={500}>Location:</Text></Group>
                      <Badge color="teal" variant="light" size="lg">{lab.location}</Badge>
                    </Group>
                  </Card>
                </Grid.Col>
              ))}
            </Grid>
          )}
        </Paper>
      </Box>

      {/* Edit Contact Modal */}
      <Modal 
        opened={infoOpen} 
        onClose={() => setInfoOpen(false)} 
        title={<Title order={4}>Propose Contact Info Changes</Title>}
      >
        <Stack spacing="md">
          <Alert icon={<Info size={16} />} color="blue" variant="outline">
             Edits to Department Phone/Email require HOD approval.
          </Alert>
          <TextInput 
            label="Department Phone" 
            value={form.phone_number} 
            onChange={e => setForm({...form, phone_number: e.target.value})} 
          />
          <TextInput 
            label="Department Email" 
            value={form.email} 
            onChange={e => setForm({...form, email: e.target.value})} 
          />
          {message && <Alert color="green">{message}</Alert>}
          <Button onClick={handleEditSubmit} loading={submitting} mt="md">Submit Request</Button>
        </Stack>
      </Modal>
    </Container>
  );
}

Facilities.propTypes = { 
  branch: PropTypes.string.isRequired,
  roles: PropTypes.arrayOf(PropTypes.string)
};
