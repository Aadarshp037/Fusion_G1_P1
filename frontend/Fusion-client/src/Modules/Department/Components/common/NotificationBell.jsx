import React, { useEffect, useState } from "react";
import { ActionIcon, Indicator, Popover, Text, Stack } from "@mantine/core";
import { Bell } from "@phosphor-icons/react";
import axios from "axios";
import { host } from "../../services/api";

export default function NotificationBell() {
    const [notifications, setNotifications] = useState([]);

    useEffect(() => {
        const fetchNotifs = async () => {
            try {
                const { data } = await axios.get(`${host}/notifications/api/notifications/`, {
                    headers: { Authorization: `Token ${localStorage.getItem("authToken")}` }
                });
                // The API might return pagination results or a direct array
                setNotifications(data.results || data || []);
            } catch (err) {
                console.error("Error fetching notifications", err);
            }
        };
        fetchNotifs();
        // optionally set interval but we'll fetch once for now
    }, []);

    return (
        <Popover position="bottom" withArrow shadow="md">
            <Popover.Target>
                <Indicator color="red" size={12} offset={7} disabled={notifications.length === 0}>
                    <ActionIcon variant="subtle" size="lg">
                        <Bell size={24} />
                    </ActionIcon>
                </Indicator>
            </Popover.Target>
            <Popover.Dropdown>
                <Stack spacing="xs">
                    {notifications.length > 0 ? notifications.map((n, i) => <Text key={i}>{n.verb}</Text>) : <Text>No new notifications</Text>}
                </Stack>
            </Popover.Dropdown>
        </Popover>
    );
}
