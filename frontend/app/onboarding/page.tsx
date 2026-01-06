"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { API_BASE_URL } from "@/lib/config";

export default function OnboardingPage() {
    const router = useRouter();
    const [step, setStep] = useState(1);
    const [formData, setFormData] = useState({
        brandName: "",
        website: "",
        productCategory: "",
        industry: "saas",
        region: "global",
        competitors: ["", "", ""]
    });
    const [loading, setLoading] = useState(false);

    const handleInputChange = (field: string, value: string) => {
        setFormData(prev => ({ ...prev, [field]: value }));
    };

    const handleCompetitorChange = (index: number, value: string) => {
        const newCompetitors = [...formData.competitors];
        newCompetitors[index] = value;
        setFormData(prev => ({ ...prev, competitors: newCompetitors }));
    };

    const handleNext = () => {
        if (step < 3) setStep(step + 1);
    };

    const handleBack = () => {
        if (step > 1) setStep(step - 1);
    };

    const handleSubmit = async () => {
        setLoading(true);

        try {
            const res = await fetch(`${API_BASE_URL}/onboarding`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(formData)
            });

            if (!res.ok) throw new Error("Failed to save onboarding data");

            router.push("/dashboard");
        } catch (err) {
            console.error(err);
            alert("Failed to save brand details. Is the backend running?");
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-background text-foreground">
            <Navbar />

            <div className="pt-24 pb-12 px-6">
                <div className="max-w-2xl mx-auto">
                    {/* Progress */}
                    <div className="flex items-center justify-between mb-12">
                        {[1, 2, 3].map(i => (
                            <div key={i} className="flex items-center">
                                <div className={`w-10 h-10 flex items-center justify-center border ${step >= i
                                    ? "bg-text-primary text-background border-text-primary"
                                    : "border-border text-text-secondary"
                                    }`}>
                                    {i}
                                </div>
                                {i < 3 && (
                                    <div className={`w-20 sm:w-32 h-px ${step > i ? "bg-text-primary" : "bg-border"
                                        }`} />
                                )}
                            </div>
                        ))}
                    </div>

                    {/* Step 1: Brand Info */}
                    {step === 1 && (
                        <div className="border border-border bg-surface p-8">
                            <h2 className="text-2xl font-bold text-text-primary mb-2">Tell us about your brand</h2>
                            <p className="text-sm text-text-secondary mb-8">
                                We'll use this to track how AI recommends you.
                            </p>

                            <div className="space-y-6">
                                <div>
                                    <label className="block text-sm font-bold text-text-primary mb-2">
                                        Brand Name *
                                    </label>
                                    <input
                                        type="text"
                                        value={formData.brandName}
                                        onChange={(e) => handleInputChange("brandName", e.target.value)}
                                        placeholder="e.g., HubSpot"
                                        className="w-full bg-background border border-border px-4 py-3 text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-text-primary"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-bold text-text-primary mb-2">
                                        Website
                                    </label>
                                    <input
                                        type="text"
                                        value={formData.website}
                                        onChange={(e) => handleInputChange("website", e.target.value)}
                                        placeholder="e.g., hubspot.com"
                                        className="w-full bg-background border border-border px-4 py-3 text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-text-primary"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-bold text-text-primary mb-2">
                                        Product Category *
                                    </label>
                                    <input
                                        type="text"
                                        value={formData.productCategory}
                                        onChange={(e) => handleInputChange("productCategory", e.target.value)}
                                        placeholder="e.g., CRM, Marketing Automation, Project Management"
                                        className="w-full bg-background border border-border px-4 py-3 text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-text-primary"
                                    />
                                </div>
                            </div>

                            <div className="mt-8 flex justify-end">
                                <button
                                    onClick={handleNext}
                                    disabled={!formData.brandName || !formData.productCategory}
                                    className="bg-text-primary text-background px-6 py-3 text-sm font-bold hover:bg-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                                >
                                    Continue →
                                </button>
                            </div>
                        </div>
                    )}

                    {/* Step 2: Competitors */}
                    {step === 2 && (
                        <div className="border border-border bg-surface p-8">
                            <h2 className="text-2xl font-bold text-text-primary mb-2">Who are your competitors?</h2>
                            <p className="text-sm text-text-secondary mb-8">
                                Add up to 3 competitors to track against.
                            </p>

                            <div className="space-y-4">
                                {formData.competitors.map((comp, index) => (
                                    <div key={index}>
                                        <label className="block text-sm font-bold text-text-primary mb-2">
                                            Competitor {index + 1} {index === 0 && "*"}
                                        </label>
                                        <input
                                            type="text"
                                            value={comp}
                                            onChange={(e) => handleCompetitorChange(index, e.target.value)}
                                            placeholder={`e.g., ${["Salesforce", "Zoho", "Pipedrive"][index]}`}
                                            className="w-full bg-background border border-border px-4 py-3 text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-text-primary"
                                        />
                                    </div>
                                ))}
                            </div>

                            <div className="mt-8 flex justify-between">
                                <button
                                    onClick={handleBack}
                                    className="border border-border text-text-secondary px-6 py-3 text-sm hover:bg-surface-hover transition-colors"
                                >
                                    ← Back
                                </button>
                                <button
                                    onClick={handleNext}
                                    disabled={!formData.competitors[0]}
                                    className="bg-text-primary text-background px-6 py-3 text-sm font-bold hover:bg-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                                >
                                    Continue →
                                </button>
                            </div>
                        </div>
                    )}

                    {/* Step 3: Industry & Region */}
                    {step === 3 && (
                        <div className="border border-border bg-surface p-8">
                            <h2 className="text-2xl font-bold text-text-primary mb-2">Final details</h2>
                            <p className="text-sm text-text-secondary mb-8">
                                Help us generate relevant prompts for your industry.
                            </p>

                            <div className="space-y-6">
                                <div>
                                    <label className="block text-sm font-bold text-text-primary mb-2">
                                        Industry
                                    </label>
                                    <select
                                        value={formData.industry}
                                        onChange={(e) => handleInputChange("industry", e.target.value)}
                                        className="w-full bg-background border border-border px-4 py-3 text-text-primary focus:outline-none focus:border-text-primary"
                                    >
                                        <option value="saas">SaaS / Software</option>
                                        <option value="ecommerce">E-commerce</option>
                                        <option value="fintech">Fintech</option>
                                        <option value="marketing">Marketing / Advertising</option>
                                        <option value="healthcare">Healthcare</option>
                                        <option value="other">Other</option>
                                    </select>
                                </div>

                                <div>
                                    <label className="block text-sm font-bold text-text-primary mb-2">
                                        Primary Region
                                    </label>
                                    <select
                                        value={formData.region}
                                        onChange={(e) => handleInputChange("region", e.target.value)}
                                        className="w-full bg-background border border-border px-4 py-3 text-text-primary focus:outline-none focus:border-text-primary"
                                    >
                                        <option value="global">Global</option>
                                        <option value="usa">USA</option>
                                        <option value="india">India</option>
                                        <option value="europe">Europe</option>
                                    </select>
                                </div>
                            </div>

                            {/* Summary */}
                            <div className="mt-8 p-4 bg-background border border-border">
                                <p className="text-xs font-mono text-text-secondary mb-2">SCAN SUMMARY</p>
                                <p className="text-sm text-text-primary">
                                    <strong>{formData.brandName}</strong> vs {formData.competitors.filter(c => c).join(", ") || "competitors"}
                                </p>
                                <p className="text-sm text-text-secondary mt-1">
                                    ~150 prompts • GPT, Gemini, Perplexity • ETA: 1-3 hours
                                </p>
                            </div>

                            <div className="mt-8 flex justify-between">
                                <button
                                    onClick={handleBack}
                                    className="border border-border text-text-secondary px-6 py-3 text-sm hover:bg-surface-hover transition-colors"
                                >
                                    ← Back
                                </button>
                                <button
                                    onClick={handleSubmit}
                                    disabled={loading}
                                    className="bg-text-primary text-background px-6 py-3 text-sm font-bold hover:bg-white transition-colors disabled:opacity-50"
                                >
                                    {loading ? "Starting Scan..." : "Start Scan →"}
                                </button>
                            </div>
                        </div>
                    )}

                    {/* Help Text */}
                    <div className="mt-8 text-center">
                        <p className="text-sm text-text-secondary">
                            Already have an account?{" "}
                            <Link href="/dashboard" className="text-text-primary hover:underline">
                                Go to Dashboard
                            </Link>
                        </p>
                    </div>
                </div>
            </div>
            <Footer />
        </div>
    );
}
