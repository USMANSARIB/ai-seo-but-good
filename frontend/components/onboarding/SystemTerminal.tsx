"use client";

import { useEffect, useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";

interface SystemTerminalProps {
    isActive: boolean;
    targetUrl: string;
    onComplete?: () => void;
}

const TERMINAL_LINES = [
    { text: "> INITIALIZING DEEP SCRAPE...", delay: 0 },
    { text: "> TARGET: {url}", delay: 500 },
    { text: "> FETCHING HOMEPAGE...", delay: 1000 },
    { text: "> FETCHING /ABOUT...", delay: 1800 },
    { text: "> FETCHING /PRICING...", delay: 2400 },
    { text: "> CONTENT CAPTURED: {length} BYTES", delay: 3200 },
    { text: "> ACTIVATING GEMINI 1.5 FLASH...", delay: 3800 },
    { text: "> DETECTING COMPETITORS...", delay: 4500 },
    { text: "> ANALYZING INDUSTRY VECTORS...", delay: 5200 },
    { text: "> [SUCCESS] IDENTITY MATRIX EXTRACTED", delay: 6000 },
];

export default function SystemTerminal({ isActive, targetUrl, onComplete }: SystemTerminalProps) {
    const [visibleLines, setVisibleLines] = useState<string[]>([]);
    const contentLengthRef = useRef(Math.floor(Math.random() * 50000) + 15000);
    const hasCompletedRef = useRef(false);

    useEffect(() => {
        if (!isActive) {
            setVisibleLines([]);
            hasCompletedRef.current = false;
            return;
        }

        // Reset content length on new activation
        contentLengthRef.current = Math.floor(Math.random() * 50000) + 15000;

        const timeouts: NodeJS.Timeout[] = [];

        TERMINAL_LINES.forEach((line, index) => {
            const timeout = setTimeout(() => {
                const text = line.text
                    .replace("{url}", targetUrl.toUpperCase())
                    .replace("{length}", contentLengthRef.current.toLocaleString());

                setVisibleLines(prev => [...prev, text]);

                // Trigger completion after last line (only once)
                if (index === TERMINAL_LINES.length - 1 && onComplete && !hasCompletedRef.current) {
                    hasCompletedRef.current = true;
                    setTimeout(onComplete, 800);
                }
            }, line.delay);

            timeouts.push(timeout);
        });

        return () => {
            timeouts.forEach(clearTimeout);
        };
    }, [isActive, targetUrl, onComplete]);

    if (!isActive && visibleLines.length === 0) return null;

    return (
        <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="w-full max-w-2xl mx-auto mt-8"
        >
            <div className="border border-border bg-background p-4 font-mono text-sm">
                <div className="flex items-center gap-2 mb-4 pb-2 border-b border-border">
                    <div className="w-3 h-3 rounded-full bg-red-500/50" />
                    <div className="w-3 h-3 rounded-full bg-yellow-500/50" />
                    <div className="w-3 h-3 rounded-full bg-green-500/50" />
                    <span className="ml-2 text-text-secondary text-xs">INTELLIGENCE_PROVIDER.exe</span>
                </div>

                <div className="space-y-1 min-h-[200px]">
                    <AnimatePresence>
                        {visibleLines.map((line, index) => (
                            <motion.div
                                key={index}
                                initial={{ opacity: 0, x: -10 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ duration: 0.2 }}
                                className={`${line.includes("[SUCCESS]")
                                    ? "text-green-400"
                                    : line.includes("GEMINI")
                                        ? "text-blue-400"
                                        : "text-text-secondary"
                                    }`}
                            >
                                {line}
                            </motion.div>
                        ))}
                    </AnimatePresence>

                    {isActive && visibleLines.length < TERMINAL_LINES.length && (
                        <motion.span
                            animate={{ opacity: [1, 0] }}
                            transition={{ duration: 0.5, repeat: Infinity }}
                            className="inline-block w-2 h-4 bg-text-primary"
                        />
                    )}
                </div>
            </div>
        </motion.div>
    );
}
