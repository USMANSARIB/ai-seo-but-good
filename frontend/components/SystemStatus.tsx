"use client";

import { useEffect, useState } from "react";

export default function SystemStatus() {
    const [status, setStatus] = useState<string>("CONNECTING...");

    useEffect(() => {
        fetch("http://127.0.0.1:8000/health")
            .then((res) => res.json())
            .then((data) => setStatus(data.status === "healthy" ? "ONLINE" : "ERROR"))
            .catch(() => setStatus("OFFLINE (Backend unreachable)"));
    }, []);

    return (
        <span className={`font-mono text-xs ${status === "ONLINE" ? "text-green-500" : "text-red-500"}`}>
            BACKEND: {status}
        </span>
    );
}
