"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { MagicSearch, SystemTerminal, PreFilledForm, AnalysisResult } from "@/components/onboarding";
import { API_BASE_URL } from "@/lib/config";

type OnboardingState = "search" | "analyzing" | "confirm";

export default function OnboardingPage() {
    const router = useRouter();
    const [state, setState] = useState<OnboardingState>("search");
    const [website, setWebsite] = useState("");
    const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const handleAnalyze = async (url: string) => {
        setWebsite(url);
        setState("analyzing");

        try {
            const res = await fetch(`${API_BASE_URL}/onboarding/analyze`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ url }),
            });

            if (!res.ok) throw new Error("Analysis failed");

            const data = await res.json();

            if (data.status === "success") {
                setAnalysisResult({
                    brand_name: data.brand_name,
                    product_category: data.product_category,
                    primary_competitors: data.primary_competitors || [],
                    target_industry: data.target_industry,
                    detected_region: data.detected_region,
                });
            } else {
                throw new Error(data.message || "Analysis failed");
            }
        } catch (err) {
            console.error("Analysis error:", err);
            // Fallback: Show form with domain-derived data
            const domain = url.replace(/^https?:\/\//, "").replace(/^www\./, "").split(".")[0];
            setAnalysisResult({
                brand_name: domain.charAt(0).toUpperCase() + domain.slice(1),
                product_category: "Software",
                primary_competitors: [],
                target_industry: "Technology",
                detected_region: "Global",
            });
        }
    };

    const handleTerminalComplete = () => {
        // Small delay before showing form
        setTimeout(() => {
            setState("confirm");
        }, 500);
    };

    const handleConfirm = async (data: AnalysisResult) => {
        setIsSubmitting(true);

        try {
            const res = await fetch(`${API_BASE_URL}/onboarding`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    brandName: data.brand_name,
                    website: website,
                    productCategory: data.product_category,
                    industry: data.target_industry,
                    region: data.detected_region,
                    competitors: data.primary_competitors,
                }),
            });

            if (!res.ok) throw new Error("Failed to save onboarding data");

            router.push("/dashboard");
        } catch (err) {
            console.error(err);
            alert("Failed to save brand details. Is the backend running?");
            setIsSubmitting(false);
        }
    };

    const handleEdit = () => {
        // Reset to allow re-entry
        setState("search");
        setAnalysisResult(null);
        setWebsite("");
    };

    return (
        <div className="min-h-screen bg-background text-foreground flex flex-col">
            <Navbar />

            <main className="flex-1 flex items-center justify-center px-6 py-24">
                <AnimatePresence mode="wait">
                    {state === "search" && (
                        <motion.div
                            key="search"
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            className="w-full"
                        >
                            <MagicSearch
                                onAnalyze={handleAnalyze}
                                isLoading={false}
                            />
                        </motion.div>
                    )}

                    {state === "analyzing" && (
                        <motion.div
                            key="analyzing"
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            className="w-full"
                        >
                            <div className="text-center mb-4">
                                <h1 className="text-2xl font-bold text-text-primary font-mono">
                                    ANALYZING: {website.toUpperCase()}
                                </h1>
                            </div>
                            <SystemTerminal
                                isActive={true}
                                targetUrl={website}
                                onComplete={handleTerminalComplete}
                            />
                        </motion.div>
                    )}

                    {state === "confirm" && analysisResult && (
                        <motion.div
                            key="confirm"
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            className="w-full"
                        >
                            <PreFilledForm
                                data={analysisResult}
                                website={website}
                                onConfirm={handleConfirm}
                                onEdit={handleEdit}
                                isSubmitting={isSubmitting}
                            />
                        </motion.div>
                    )}
                </AnimatePresence>
            </main>

            <Footer />
        </div>
    );
}
