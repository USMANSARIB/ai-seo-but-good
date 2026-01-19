"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Check, Edit2, X } from "lucide-react";

export interface AnalysisResult {
    brand_name: string;
    product_category: string;
    primary_competitors: string[];
    target_industry: string;
    detected_region: string;
}

interface PreFilledFormProps {
    data: AnalysisResult;
    website: string;
    onConfirm: (data: AnalysisResult) => void;
    onGenerateStrategy: (data: AnalysisResult, sampleSize: number) => void;
    onEdit: () => void;
    isSubmitting: boolean;
}

export default function PreFilledForm({
    data,
    website,
    onConfirm,
    onGenerateStrategy,
    onEdit,
    isSubmitting
}: PreFilledFormProps) {
    const [isEditing, setIsEditing] = useState(false);
    const [editData, setEditData] = useState<AnalysisResult>(data);
    const [competitorInput, setCompetitorInput] = useState("");
    const [sampleSize, setSampleSize] = useState(50);

    const handleSubmit = () => {
        onConfirm(isEditing ? editData : data);
    };

    const handleFieldChange = (field: keyof AnalysisResult, value: string) => {
        setEditData(prev => ({ ...prev, [field]: value }));
    };

    const addCompetitor = () => {
        if (competitorInput.trim() && editData.primary_competitors.length < 5) {
            setEditData(prev => ({
                ...prev,
                primary_competitors: [...prev.primary_competitors, competitorInput.trim()]
            }));
            setCompetitorInput("");
        }
    };

    const removeCompetitor = (index: number) => {
        setEditData(prev => ({
            ...prev,
            primary_competitors: prev.primary_competitors.filter((_, i) => i !== index)
        }));
    };

    const displayData = isEditing ? editData : data;

    return (
        <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, ease: "easeOut" }}
            className="w-full max-w-2xl mx-auto"
        >
            <div className="border border-border bg-surface">
                {/* Header */}
                <div className="p-4 border-b border-border flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <div className={`w-2 h-2 rounded-full ${isEditing ? "bg-yellow-400" : "bg-green-400"} animate-pulse`} />
                        <span className="font-mono text-sm text-text-secondary">
                            {isEditing ? "MANUAL EDIT MODE" : "IDENTITY EXTRACTED"}
                        </span>
                    </div>
                    <button
                        onClick={() => setIsEditing(!isEditing)}
                        className="flex items-center gap-1 text-xs text-text-secondary hover:text-text-primary transition-colors"
                    >
                        {isEditing ? (
                            <>
                                <Check size={12} />
                                DONE EDITING
                            </>
                        ) : (
                            <>
                                <Edit2 size={12} />
                                EDIT MANUALLY
                            </>
                        )}
                    </button>
                </div>

                {/* Form Fields */}
                <div className="p-6 space-y-4">
                    <EditableField
                        label="BRAND NAME"
                        value={displayData.brand_name}
                        isEditing={isEditing}
                        onChange={(v) => handleFieldChange("brand_name", v)}
                    />
                    <FormField label="WEBSITE" value={website} />
                    <EditableField
                        label="PRODUCT CATEGORY"
                        value={displayData.product_category}
                        isEditing={isEditing}
                        onChange={(v) => handleFieldChange("product_category", v)}
                    />
                    <EditableField
                        label="TARGET INDUSTRY"
                        value={displayData.target_industry}
                        isEditing={isEditing}
                        onChange={(v) => handleFieldChange("target_industry", v)}
                    />
                    <EditableField
                        label="REGION"
                        value={displayData.detected_region}
                        isEditing={isEditing}
                        onChange={(v) => handleFieldChange("detected_region", v)}
                    />

                    {/* Competitors */}
                    <div>
                        <label className="block text-xs font-mono text-text-secondary mb-2">
                            {isEditing ? "COMPETITORS (ADD/REMOVE)" : "DETECTED COMPETITORS"}
                        </label>
                        <div className="flex flex-wrap gap-2">
                            {displayData.primary_competitors.length > 0 ? (
                                displayData.primary_competitors.map((comp, i) => (
                                    <span
                                        key={i}
                                        className="px-3 py-1 bg-background border border-border text-sm text-text-primary flex items-center gap-2"
                                    >
                                        {comp}
                                        {isEditing && (
                                            <button
                                                onClick={() => removeCompetitor(i)}
                                                className="text-text-secondary hover:text-red-400"
                                            >
                                                <X size={12} />
                                            </button>
                                        )}
                                    </span>
                                ))
                            ) : (
                                <span className="text-text-secondary text-sm">
                                    No competitors detected
                                </span>
                            )}
                        </div>
                        {isEditing && (
                            <div className="flex gap-2 mt-2">
                                <input
                                    type="text"
                                    value={competitorInput}
                                    onChange={(e) => setCompetitorInput(e.target.value)}
                                    onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), addCompetitor())}
                                    placeholder="Add competitor..."
                                    className="flex-1 bg-background border border-border px-3 py-2 text-sm text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-text-primary"
                                />
                                <button
                                    onClick={addCompetitor}
                                    className="px-3 py-2 border border-border text-text-secondary hover:text-text-primary hover:border-text-primary transition-colors text-sm"
                                >
                                    ADD
                                </button>
                            </div>
                        )}
                    </div>
                </div>

                {/* Summary */}
                <div className="mx-6 mb-6 p-4 bg-background border border-border">
                    <p className="text-xs font-mono text-text-secondary mb-2">SCAN PREVIEW</p>
                    <p className="text-sm text-text-primary">
                        <strong>{displayData.brand_name}</strong> vs{" "}
                        {displayData.primary_competitors.slice(0, 3).join(", ") || "competitors"}
                    </p>
                    <p className="text-sm text-text-secondary mt-1">
                        ~150 prompts • GPT, Gemini, Perplexity • ETA: 1-3 hours
                    </p>
                </div>

                {/* Action */}
                <div className="p-6 pt-0 space-y-3">
                    {/* Sample Size Selector */}
                    <div className="flex items-center justify-between p-3 bg-background border border-border">
                        <label className="text-xs font-mono text-text-secondary">PROMPTS TO GENERATE</label>
                        <select
                            value={sampleSize}
                            onChange={(e) => setSampleSize(Number(e.target.value))}
                            className="bg-transparent border border-border px-3 py-1 text-sm text-text-primary cursor-pointer focus:outline-none focus:border-text-primary"
                        >
                            <option value={10}>10 (Quick Test)</option>
                            <option value={50}>50 (Standard)</option>
                            <option value={100}>100 (Thorough)</option>
                            <option value={150}>150 (Deep)</option>
                            <option value={200}>200 (Maximum)</option>
                        </select>
                    </div>

                    <button
                        onClick={() => onGenerateStrategy(isEditing ? editData : data, sampleSize)}
                        disabled={isSubmitting || !displayData.brand_name}
                        className="w-full bg-text-primary text-background py-4 text-sm font-bold hover:bg-white transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
                    >
                        {isSubmitting ? (
                            "GENERATING STRATEGY..."
                        ) : (
                            <>
                                <Check size={16} />
                                GENERATE STRATEGY ({sampleSize} PROMPTS)
                            </>
                        )}
                    </button>
                </div>
            </div>
        </motion.div>
    );
}

function FormField({ label, value }: { label: string; value: string }) {
    return (
        <div>
            <label className="block text-xs font-mono text-text-secondary mb-1">
                {label}
            </label>
            <div className="w-full bg-background border border-border px-4 py-3 text-text-primary">
                {value || "—"}
            </div>
        </div>
    );
}

function EditableField({
    label,
    value,
    isEditing,
    onChange
}: {
    label: string;
    value: string;
    isEditing: boolean;
    onChange: (value: string) => void;
}) {
    return (
        <div>
            <label className="block text-xs font-mono text-text-secondary mb-1">
                {label}
            </label>
            {isEditing ? (
                <input
                    type="text"
                    value={value}
                    onChange={(e) => onChange(e.target.value)}
                    className="w-full bg-background border border-border px-4 py-3 text-text-primary focus:outline-none focus:border-text-primary"
                />
            ) : (
                <div className="w-full bg-background border border-border px-4 py-3 text-text-primary">
                    {value || "—"}
                </div>
            )}
        </div>
    );
}
