/**
 * components/tables/AnnouncementsTable.jsx
 * Renders announcements for a given branch.
 * API call via services/api.js. Date formatting via utils/helpers.js.
 * Previously: Announcements.jsx had inline fetch() and inline formatDate logic.
 */

import React, { useEffect, useState, Suspense } from "react";
import PropTypes from "prop-types";
import { Grid, Paper, Flex, Text, Divider, Badge, Title, Box, Button, Table } from "@mantine/core";
import { fetchAnnouncementsByBranch, deleteAnnouncement } from "../../services/api";
import { formatDateWithPeriod } from "../../utils/helpers";

export default function AnnouncementsTable({ branch, role }) {
  const [announcements, setAnnouncements] = useState([]);

  useEffect(() => {
    fetchAnnouncementsByBranch(branch)           // ← service call
      .then(({ data }) =>
        setAnnouncements(
          (data || []).map((a) => ({ ...a, ann_date: formatDateWithPeriod(a.ann_date) }))
        )
      )
      .catch((err) => console.error("Error fetching announcements:", err));
  }, [branch]);

  const handleDelete = (id) => {
    deleteAnnouncement(id)
      .then(() => {
        setAnnouncements((prev) => prev.filter((a) => a.id !== id));
      })
      .catch((err) => console.error("Error deleting announcement:", err));
  };

  return (
    <Suspense fallback={<Text>Loading announcements...</Text>}>
      {announcements.length > 0 ? (
        <Paper withBorder radius="md" p="md" shadow="sm">
          <div style={{ overflowX: "auto" }}>
            <Table highlightOnHover verticalSpacing="md" horizontalSpacing="lg">
              <thead style={{ backgroundColor: "#f8f9fa" }}>
                <tr>
                  <th style={{ borderRadius: '8px 0 0 0' }}>Date</th>
                  <th>Department / Category</th>
                  <th style={{ width: '50%' }}>Announcement Message</th>
                  <th>Author</th>
                  {role && role.toLowerCase() === "hod" && (
                    <th style={{ textAlign: 'right', borderRadius: '0 8px 0 0' }}>Action</th>
                  )}
                </tr>
              </thead>
              <tbody>
                {announcements.map((announcement) => (
                  <tr key={announcement.id}>
                    <td>
                      <Text size="sm">{announcement.ann_date}</Text>
                    </td>
                    <td>
                      <Badge color="blue" variant="outline" size="sm">
                        {branch} Department
                      </Badge>
                    </td>
                    <td>
                      <Text size="sm" style={{ whiteSpace: 'normal', lineHeight: 1.5 }}>
                        {announcement.message || "No details available."}
                      </Text>
                    </td>
                    <td>
                      <Badge color="gray" variant="light" size="sm">
                        {announcement.maker_name || announcement.maker_id || "Unknown"}
                      </Badge>
                    </td>
                    {role && role.toLowerCase() === "hod" && (
                      <td style={{ textAlign: 'right' }}>
                        <Button 
                          color="red" 
                          size="xs" 
                          variant="light" 
                          onClick={() => handleDelete(announcement.id)}
                        >
                          Delete
                        </Button>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
        </Paper>
      ) : (
        <Paper p="xl" withBorder style={{ textAlign: 'center', backgroundColor: '#f9f9f9', borderRadius: '12px' }}>
          <Text color="dimmed">No announcements available for this branch.</Text>
        </Paper>
      )}
    </Suspense>
  );
}

AnnouncementsTable.propTypes = { 
  branch: PropTypes.string.isRequired,
  role: PropTypes.string
};
