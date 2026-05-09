/**
 * components/common/AboutUs.jsx
 * Dynamic department information component.
 * DEPT-UC-009 — Displays timetable.
 * DEPT-UC-010 — Allows Dept Admin to propose changes to info.
 */
import React, { useState, useEffect } from "react";
import PropTypes from "prop-types";
import { 
  Table, Button, Text, Loader, Center, Box, Group, Modal, 
  Stack, TextInput, Textarea, Title, Alert, ActionIcon 
} from "@mantine/core";
import { Link as LinkIcon, PencilSimple, Info } from "@phosphor-icons/react";
import { fetchTimetable, fetchDepartmentInfo, submitDeptChangeRequest } from "../../services/api";

export default function AboutUs({ branch, roles }) {
  const [dynamicTt, setDynamicTt] = useState(null);
  const [deptLive, setDeptLive] = useState(null);
  const [loading, setLoading] = useState(true);
  const [editOpen, setEditOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState("");
  
  // Form state for edits
  const [form, setForm] = useState({
    about: "",
    vision: "",
    phone_number: "",
    email: ""
  });

  const isEditor = roles && roles.includes("dept_admin");

  useEffect(() => {
    loadData();
  }, [branch]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [ttRes, infoRes] = await Promise.all([
        fetchTimetable(branch),
        fetchDepartmentInfo() // Usually returns list or specific object
      ]);
      
      if (ttRes.data && ttRes.data.length > 0) setDynamicTt(ttRes.data[0]);
      
      // Handle Information fetch. If infoRes.data is a list, find matching dept.
      // Assuming backend information endpoint returns for the user's dept or all.
      if (infoRes.data) {
          const infoList = Array.isArray(infoRes.data) ? infoRes.data : [infoRes.data];
          const info = infoList.find(i => i.department_name === branch) || infoList[0];
          setDeptLive(info);
          if (info) {
              setForm({
                  about: info.about || "",
                  vision: info.vision || "",
                  phone_number: String(info.phone_number || ""),
                  email: info.email || ""
              });
          }
      }
    } catch (err) {
      console.error("Error loading department data", err);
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
      setMessage("Change request submitted to HOD for review!");
      setTimeout(() => setEditOpen(false), 2000);
    } catch (err) {
      alert("Failed to submit request.");
    } finally {
      setSubmitting(false);
    }
  };

  const renderTimetable = () => {
    if (loading) return <Center><Loader size="sm" /></Center>;
    if (dynamicTt) {
      if (dynamicTt.is_link) {
        return (
          <Box mt="xs">
            <Button component="a" href={dynamicTt.link} target="_blank" size="xs" variant="gradient" gradient={{ from: 'indigo', to: 'cyan' }} leftIcon={<LinkIcon size={16} />}>
              View Latest Timetable
            </Button>
          </Box>
        );
      } else if (dynamicTt.entries && dynamicTt.entries.length > 0) {
        return (
          <div style={{ overflowX: "auto", marginTop: "10px" }}>
            <Table withBorder withColumnBorders striped p="xs" fontSize="xs">
              <thead>
                <tr><th>Day</th><th>Start</th><th>End</th><th>Subject</th><th>Room</th></tr>
              </thead>
              <tbody>
                {dynamicTt.entries.map((e, i) => (
                  <tr key={i}>
                    <td>{e.day}</td><td>{e.start_time}</td><td>{e.end_time}</td>
                    <td>{e.subject}</td><td>{e.room}</td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
        );
      }
    }
    return <Text size="sm" c="dimmed">No timetable available.</Text>;
  };

  return (
    <Stack spacing="xl">
      <Group position="apart" align="flex-start">
        <Stack spacing={4}>
          <Title order={2}>{branch} Department</Title>
          <Text c="dimmed" size="sm">Information and Academic Overview</Text>
        </Stack>
        {isEditor && (
          <Button 
            leftIcon={<PencilSimple size={18} />} 
            variant="light" 
            onClick={() => setEditOpen(true)}
          >
            Propose Info Change
          </Button>
        )}
      </Group>

      <Box>
        <Title order={4} mb="xs">About the Department</Title>
        <Text style={{ whiteSpace: "pre-wrap" }}>
          {deptLive?.about && deptLive.about !== "--" ? deptLive.about :  "Details are not available for this branch at the moment."}
        </Text>
      </Box>

      <Box>
        <Title order={4} mb="xs">Vision</Title>
        <Text italic c="gray.7">
          {deptLive?.vision && deptLive.vision !== "--" ? deptLive.vision : "To produce excellence in engineering and design."}
        </Text>
      </Box>

      <Group grow align="flex-start">
         <Box p="md" style={{ border: "1px solid #e9ecef", borderRadius: 8 }}>
            <Title order={5} mb="xs">Contact Details</Title>
            <Text size="sm"><b>Phone:</b> {deptLive?.phone_number || "NA"}</Text>
            <Text size="sm"><b>Email:</b> {deptLive?.email || "NA"}</Text>
         </Box>
         <Box p="md" style={{ border: "1px solid #e9ecef", borderRadius: 8 }}>
            <Title order={5} mb="xs">Timetable</Title>
            {renderTimetable()}
         </Box>
      </Group>

      {/* Edit Modal */}
      <Modal 
        opened={editOpen} 
        onClose={() => setEditOpen(false)} 
        title={<Title order={4}>Propose Changes to Department Info</Title>}
        size="lg"
      >
        <Stack spacing="md">
          <Alert icon={<Info size={16} />} title="Workflow Info" color="blue" variant="outline">
             Your changes will not be visible immediately. They will be sent to the HOD for review and approval.
          </Alert>
          <Textarea 
            label="About Department" 
            rows={4} 
            value={form.about} 
            onChange={e => setForm({...form, about: e.target.value})} 
          />
          <Textarea 
            label="Vision Statement" 
            rows={2} 
            value={form.vision} 
            onChange={e => setForm({...form, vision: e.target.value})} 
          />
          <Group grow>
            <TextInput 
                label="Public Phone" 
                value={form.phone_number} 
                onChange={e => setForm({...form, phone_number: e.target.value})} 
            />
            <TextInput 
                label="Public Email" 
                value={form.email} 
                onChange={e => setForm({...form, email: e.target.value})} 
            />
          </Group>
          {message && <Alert color="green">{message}</Alert>}
          <Button onClick={handleEditSubmit} loading={submitting} mt="md">Submit to HOD</Button>
        </Stack>
      </Modal>
    </Stack>
  );
}

AboutUs.propTypes = { 
  branch: PropTypes.string.isRequired,
  roles: PropTypes.arrayOf(PropTypes.string)
};
