"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import {
    MagicSearch,
    SystemTerminal,
    PreFilledForm,
    StrategyReview,
    AnalysisResult,
    Behavior
} from "@/components/onboarding";
import { API_BASE_URL } from "@/lib/config";

type OnboardingState = "search" | "analyzing" | "confirm" | "strategy_review";

export default function OnboardingPage() {
    const router = useRouter();
    const [state, setState] = useState<OnboardingState>("search");
    const [website, setWebsite] = useState("");
    const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
    const [behaviors, setBehaviors] = useState<Behavior[]>([]);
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
        setTimeout(() => {
            setState("confirm");
        }, 500);
    };

    const handleGenerateStrategy = async (data: AnalysisResult, sampleSize: number) => {
        setIsSubmitting(true);

        // Create abort controller with 120 second timeout (DeepSeek R1 is slow)
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 120000);

        try {
            const res = await fetch(`${API_BASE_URL}/onboarding/strategy/preview`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    website: website,
                    sample_size: sampleSize,
                    market_context: `${data.target_industry} in ${data.detected_region}`,
                    competitors: data.primary_competitors,
                }),
                signal: controller.signal,
            });

            clearTimeout(timeoutId);

            if (!res.ok) throw new Error("Strategy generation failed");

            const result = await res.json();

            if (result.status === "success" && result.behaviors) {
                setBehaviors(result.behaviors);
                setState("strategy_review");
            } else {
                throw new Error("No behaviors returned");
            }
        } catch (err: any) {
            clearTimeout(timeoutId);
            console.error("Strategy generation error:", err);
            if (err.name === 'AbortError') {
                alert("Strategy generation timed out (2 min). Try a smaller sample size (10).");
            } else {
                alert("Failed to generate strategy. Check backend logs or try again.");
            }
        } finally {
            setIsSubmitting(false);
        }
    };

    const handleConfirmStrategy = async (finalBehaviors: Behavior[]) => {
        setIsSubmitting(true);

        try {
            // First, save the brand to database
            if (analysisResult) {
                await fetch(`${API_BASE_URL}/onboarding`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        brandName: analysisResult.brand_name,
                        website: website,
                        productCategory: analysisResult.product_category,
                        industry: analysisResult.target_industry,
                        region: analysisResult.detected_region,
                        competitors: analysisResult.primary_competitors,
                    }),
                });
            }

            // Then push behaviors to queue
            const res = await fetch(`${API_BASE_URL}/onboarding/strategy/confirm`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ behaviors: finalBehaviors }),
            });

            if (!res.ok) throw new Error("Failed to confirm strategy");

            router.push("/dashboard");
        } catch (err) {
            console.error(err);
            alert("Failed to finalize strategy. Is the backend running?");
            setIsSubmitting(false);
        }
    };

    // Legacy direct confirm (bypasses strategy review)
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
        setState("search");
        setAnalysisResult(null);
        setWebsite("");
        setBehaviors([]);
    };

    const handleBackToForm = () => {
        setState("confirm");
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
                                onGenerateStrategy={handleGenerateStrategy}
                                onEdit={handleEdit}
                                isSubmitting={isSubmitting}
                            />
                        </motion.div>
                    )}

                    {state === "strategy_review" && behaviors.length > 0 && (
                        <motion.div
                            key="strategy_review"
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            className="w-full"
                        >
                            <StrategyReview
                                behaviors={behaviors}
                                onConfirm={handleConfirmStrategy}
                                onBack={handleBackToForm}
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
