"use client";

import { useState } from "react";
import { motion, Reorder } from "framer-motion";
import { GripVertical, ChevronLeft, ChevronRight, Check, Edit2, X } from "lucide-react";

export interface Behavior {
    prompt: string;
    persona: string;
    priority_score: number;
    tier: "HIGH" | "MEDIUM" | "LOW";
    reasoning: string;
}

interface StrategyReviewProps {
    behaviors: Behavior[];
    onConfirm: (behaviors: Behavior[]) => void;
    onBack: () => void;
    isSubmitting: boolean;
}

const ITEMS_PER_PAGE = 10;

export default function StrategyReview({
    behaviors: initialBehaviors,
    onConfirm,
    onBack,
    isSubmitting
}: StrategyReviewProps) {
    const [behaviors, setBehaviors] = useState<Behavior[]>(initialBehaviors);
    const [currentPage, setCurrentPage] = useState(0);
    const [editingIndex, setEditingIndex] = useState<number | null>(null);

    const totalPages = Math.ceil(behaviors.length / ITEMS_PER_PAGE);
    const startIndex = currentPage * ITEMS_PER_PAGE;
    const currentItems = behaviors.slice(startIndex, startIndex + ITEMS_PER_PAGE);

    const handleReorder = (newOrder: Behavior[]) => {
        // Update the slice in the main array
        const updatedBehaviors = [...behaviors];
        newOrder.forEach((item, i) => {
            updatedBehaviors[startIndex + i] = item;
        });
        setBehaviors(updatedBehaviors);
    };

    const handleTierChange = (index: number, newTier: "HIGH" | "MEDIUM" | "LOW") => {
        const globalIndex = startIndex + index;
        const updated = [...behaviors];
        updated[globalIndex] = {
            ...updated[globalIndex],
            tier: newTier,
            priority_score: newTier === "HIGH" ? 0.9 : newTier === "MEDIUM" ? 0.6 : 0.3
        };
        setBehaviors(updated);
    };

    const handleDelete = (index: number) => {
        const globalIndex = startIndex + index;
        const updated = behaviors.filter((_, i) => i !== globalIndex);
        setBehaviors(updated);
        // Adjust page if needed
        if (startIndex >= updated.length && currentPage > 0) {
            setCurrentPage(currentPage - 1);
        }
    };

    const tierColor = (tier: string) => {
        switch (tier) {
            case "HIGH": return "text-red-400 border-red-400/30 bg-red-400/10";
            case "MEDIUM": return "text-yellow-400 border-yellow-400/30 bg-yellow-400/10";
            case "LOW": return "text-green-400 border-green-400/30 bg-green-400/10";
            default: return "text-text-secondary";
        }
    };

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
            className="w-full max-w-4xl mx-auto"
        >
            <div className="border border-border bg-surface">
                {/* Header */}
                <div className="p-4 border-b border-border flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <div className="w-2 h-2 rounded-full bg-yellow-400 animate-pulse" />
                        <span className="font-mono text-sm text-text-secondary">
                            STRATEGY REVIEW • {behaviors.length} PROMPTS
                        </span>
                    </div>
                    <span className="font-mono text-xs text-text-secondary">
                        Page {currentPage + 1} of {totalPages}
                    </span>
                </div>

                {/* Reorderable List */}
                <div className="p-4 space-y-2 min-h-[400px]">
                    <Reorder.Group
                        axis="y"
                        values={currentItems}
                        onReorder={handleReorder}
                        className="space-y-2"
                    >
                        {currentItems.map((item, index) => (
                            <Reorder.Item
                                key={`${item.prompt}-${startIndex + index}`}
                                value={item}
                                className="flex items-center gap-3 p-3 bg-background border border-border cursor-grab active:cursor-grabbing hover:border-text-secondary transition-colors"
                            >
                                <GripVertical size={16} className="text-text-secondary flex-shrink-0" />

                                <div className="flex-1 min-w-0">
                                    <p className="text-sm text-text-primary truncate">{item.prompt}</p>
                                    <p className="text-xs text-text-secondary mt-1">
                                        {item.persona} • {item.reasoning}
                                    </p>
                                </div>

                                {/* Tier Selector */}
                                <select
                                    value={item.tier}
                                    onChange={(e) => handleTierChange(index, e.target.value as "HIGH" | "MEDIUM" | "LOW")}
                                    className={`px-2 py-1 text-xs font-mono border rounded bg-transparent cursor-pointer ${tierColor(item.tier)}`}
                                >
                                    <option value="HIGH">HIGH</option>
                                    <option value="MEDIUM">MEDIUM</option>
                                    <option value="LOW">LOW</option>
                                </select>

                                {/* Delete Button */}
                                <button
                                    onClick={() => handleDelete(index)}
                                    className="p-1 text-text-secondary hover:text-red-400 transition-colors"
                                >
                                    <X size={14} />
                                </button>
                            </Reorder.Item>
                        ))}
                    </Reorder.Group>
                </div>

                {/* Pagination */}
                <div className="p-4 border-t border-border flex items-center justify-between">
                    <button
                        onClick={() => setCurrentPage(Math.max(0, currentPage - 1))}
                        disabled={currentPage === 0}
                        className="flex items-center gap-1 px-3 py-2 text-sm text-text-secondary hover:text-text-primary disabled:opacity-30 transition-colors"
                    >
                        <ChevronLeft size={16} /> Previous
                    </button>

                    <div className="flex gap-1">
                        {Array.from({ length: Math.min(5, totalPages) }).map((_, i) => {
                            const pageNum = currentPage < 3 ? i : currentPage - 2 + i;
                            if (pageNum >= totalPages) return null;
                            return (
                                <button
                                    key={pageNum}
                                    onClick={() => setCurrentPage(pageNum)}
                                    className={`w-8 h-8 text-xs font-mono border ${pageNum === currentPage
                                            ? "bg-text-primary text-background border-text-primary"
                                            : "bg-transparent text-text-secondary border-border hover:border-text-secondary"
                                        }`}
                                >
                                    {pageNum + 1}
                                </button>
                            );
                        })}
                    </div>

                    <button
                        onClick={() => setCurrentPage(Math.min(totalPages - 1, currentPage + 1))}
                        disabled={currentPage >= totalPages - 1}
                        className="flex items-center gap-1 px-3 py-2 text-sm text-text-secondary hover:text-text-primary disabled:opacity-30 transition-colors"
                    >
                        Next <ChevronRight size={16} />
                    </button>
                </div>

                {/* Actions */}
                <div className="p-4 border-t border-border flex gap-3">
                    <button
                        onClick={onBack}
                        className="flex-1 py-3 border border-border text-text-secondary hover:text-text-primary hover:border-text-secondary transition-colors text-sm"
                    >
                        ← Back to Form
                    </button>
                    <button
                        onClick={() => onConfirm(behaviors)}
                        disabled={isSubmitting || behaviors.length === 0}
                        className="flex-1 bg-text-primary text-background py-3 text-sm font-bold hover:bg-white transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
                    >
                        {isSubmitting ? (
                            "PUSHING TO QUEUE..."
                        ) : (
                            <>
                                <Check size={16} />
                                APPROVE STRATEGY ({behaviors.length})
                            </>
                        )}
                    </button>
                </div>
            </div>
        </motion.div>
    );
}
