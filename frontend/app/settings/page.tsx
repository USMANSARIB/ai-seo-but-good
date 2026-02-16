"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { API_BASE_URL } from "@/lib/config";

export default function SettingsPage() {
    const router = useRouter();
    const [formData, setFormData] = useState({
        brandName: "",
        website: "",
        industry: "saas",
        competitors: ["", "", ""]
    });

    // Scan Config State
    const [scanConfig, setScanConfig] = useState({
        models: {
            chatgpt: true,
            gemini: true,
            perplexity: true
        },
        promptsPerModel: 50, // Default to all strategy prompts
        strategySize: 50 // Number of prompts DeepSeek generates
    });

    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [activeSection, setActiveSection] = useState("general");

    useEffect(() => {
        fetch(`${API_BASE_URL}/config`)
            .then(res => res.json())
            .then(data => {
                if (data.org_id) {
                    const myBrand = data.brands.find((b: any) => !b.is_competitor);
                    const comps = data.brands.filter((b: any) => b.is_competitor).map((b: any) => b.name);

                    if (data.settings) {
                        setScanConfig((prev: any) => ({ ...prev, ...data.settings }));
                    } else {
                        // Backwards compatibility or default
                    }
                    setFormData({
                        brandName: myBrand?.name || "",
                        website: myBrand?.domain || "",
                        industry: myBrand?.industry || "saas",
                        competitors: comps.length > 0 ? comps : ["", "", ""]
                    });
                }
                setLoading(false);
            })
            .catch(err => {
                console.error(err);
                setLoading(false);
            });
    }, []);

    const handleInputChange = (field: string, value: string) => {
        setFormData(prev => ({ ...prev, [field]: value }));
    };

    const handleCompetitorChange = (index: number, value: string) => {
        const newCompetitors = [...formData.competitors];
        newCompetitors[index] = value;
        setFormData(prev => ({ ...prev, competitors: newCompetitors }));
    };

    const handleModelToggle = (model: string) => {
        setScanConfig(prev => ({
            ...prev,
            models: { ...prev.models, [model]: !prev.models[model as keyof typeof prev.models] }
        }));
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setSaving(true);

        try {
            // Update Core Data
            const res = await fetch(`${API_BASE_URL}/settings`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    brandName: formData.brandName,
                    website: formData.website,
                    industry: formData.industry,
                    competitors: formData.competitors.filter(c => c.trim() !== ""),
                    scanConfig: scanConfig
                })
            });

            if (!res.ok) throw new Error("Failed to save settings");

            // Mock saving scan config (locally)
            console.log("Saving scan config:", scanConfig);

            alert("Settings updated successfully!");
            router.push("/dashboard");
        } catch (err) {
            console.error(err);
            alert("Failed to save settings.");
            setSaving(false);
        }
    };

    if (loading) {
        return <div className="min-h-screen bg-background flex items-center justify-center font-mono">LOADING CONFIG...</div>;
    }

    return (
        <div className="min-h-screen bg-background text-foreground">
            <Navbar />
            <div className="pt-24 pb-12 px-6">
                <div className="max-w-4xl mx-auto flex flex-col md:flex-row gap-8">

                    {/* Sidebar Nav */}
                    <div className="w-full md:w-64 space-y-2">
                        <h2 className="text-xs font-mono text-text-secondary uppercase tracking-widest mb-4 px-3">Configuration</h2>
                        {['general', 'competitors', 'scanning'].map(section => (
                            <button
                                key={section}
                                onClick={() => setActiveSection(section)}
                                className={`w-full text-left px-3 py-2 text-sm font-bold transition-colors ${activeSection === section ? 'bg-surface border-l-2 border-text-primary text-text-primary' : 'text-text-secondary hover:text-text-primary'
                                    }`}
                            >
                                {section.charAt(0).toUpperCase() + section.slice(1)}
                            </button>
                        ))}
                    </div>

                    {/* Main Content */}
                    <div className="flex-1">
                        <form onSubmit={handleSubmit} className="space-y-8">

                            {/* General Section */}
                            <div className={activeSection === 'general' ? 'block' : 'hidden'}>
                                <div className="border border-border bg-surface p-8">
                                    <h2 className="text-xl font-bold text-text-primary mb-6">General Information</h2>
                                    <div className="space-y-6">
                                        <div>
                                            <label className="block text-xs font-mono text-text-secondary mb-2 uppercase">Brand Name</label>
                                            <input type="text" value={formData.brandName} onChange={(e) => handleInputChange("brandName", e.target.value)}
                                                className="w-full bg-background border border-border px-4 py-3 text-white focus:outline-none focus:border-text-primary" required />
                                        </div>
                                        <div>
                                            <label className="block text-xs font-mono text-text-secondary mb-2 uppercase">Website Domain</label>
                                            <input type="text" value={formData.website} onChange={(e) => handleInputChange("website", e.target.value)}
                                                className="w-full bg-background border border-border px-4 py-3 text-white focus:outline-none focus:border-text-primary" placeholder="example.com" />
                                        </div>
                                        <div>
                                            <label className="block text-xs font-mono text-text-secondary mb-2 uppercase">Industry Vertical</label>
                                            <select value={formData.industry} onChange={(e) => handleInputChange("industry", e.target.value)}
                                                className="w-full bg-background border border-border px-4 py-3 text-white focus:outline-none focus:border-text-primary">
                                                <option value="saas">SaaS / B2B Tech</option>
                                                <option value="ecommerce">E-Commerce</option>
                                                <option value="fintech">FinTech</option>
                                                <option value="healthcare">Healthcare</option>
                                            </select>
                                        </div>
                                    </div>
                                </div>
                            </div>

                            {/* Competitor Section */}
                            <div className={activeSection === 'competitors' ? 'block' : 'hidden'}>
                                <div className="border border-border bg-surface p-8">
                                    <h2 className="text-xl font-bold text-text-primary mb-6">Competitive Landscape</h2>
                                    <p className="text-sm text-text-secondary mb-6">Identify top 3 rivals to track share-of-model against.</p>
                                    <div className="space-y-4">
                                        {formData.competitors.map((comp, i) => (
                                            <div key={i}>
                                                <label className="block text-xs font-mono text-text-secondary mb-2 uppercase">Competitor #{i + 1}</label>
                                                <input type="text" value={comp} onChange={(e) => handleCompetitorChange(i, e.target.value)}
                                                    className="w-full bg-background border border-border px-4 py-3 text-white focus:outline-none focus:border-text-primary"
                                                    placeholder={`Competitor name`} />
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>

                            {/* Scanning Section */}
                            <div className={activeSection === 'scanning' ? 'block' : 'hidden'}>
                                <div className="border border-border bg-surface p-8">
                                    <h2 className="text-xl font-bold text-text-primary mb-6">Scan Configuration</h2>
                                    <p className="text-sm text-text-secondary mb-6">
                                        Control how your AI visibility scans are executed across models.
                                    </p>

                                    <div className="mb-8">
                                        <h3 className="text-sm font-bold text-text-primary mb-4">Target AI Models</h3>
                                        <p className="text-xs text-text-secondary mb-3">
                                            Select which models to include in your scans. All enabled models will execute the same strategy-generated prompts.
                                        </p>
                                        <div className="grid grid-cols-1 gap-3">
                                            {Object.entries(scanConfig.models).map(([model, enabled]) => (
                                                <div key={model}
                                                    onClick={() => handleModelToggle(model)}
                                                    className={`cursor-pointer border px-4 py-3 flex items-center justify-between transition-colors ${enabled ? 'bg-white/5 border-text-primary' : 'bg-background border-border text-text-secondary'
                                                        }`}
                                                >
                                                    <div>
                                                        <span className="capitalize font-bold text-sm">{model === 'chatgpt' ? 'ChatGPT' : model.charAt(0).toUpperCase() + model.slice(1)}</span>
                                                        <p className="text-xs text-text-secondary mt-1">
                                                            {model === 'chatgpt' && 'OpenAI GPT-4 / GPT-4o'}
                                                            {model === 'gemini' && 'Google Gemini Pro'}
                                                            {model === 'perplexity' && 'Perplexity AI'}
                                                        </p>
                                                    </div>
                                                    <div className={`w-3 h-3 rounded-full ${enabled ? 'bg-green-500' : 'bg-border'}`} />
                                                </div>
                                            ))}
                                        </div>
                                    </div>

                                    <div className="mb-8">
                                        <h3 className="text-sm font-bold text-text-primary mb-4">Strategy Generation</h3>
                                        <div>
                                            <label className="block text-xs font-mono text-text-secondary mb-2 uppercase">Prompts Per Strategy</label>
                                            <div className="flex items-center gap-4">
                                                <input
                                                    type="range"
                                                    min="10"
                                                    max="200"
                                                    step="10"
                                                    value={scanConfig.strategySize || 50}
                                                    onChange={(e) => setScanConfig((prev: any) => ({ ...prev, strategySize: parseInt(e.target.value) }))}
                                                    className="flex-1 h-2 bg-surface border border-border rounded-lg appearance-none cursor-pointer accent-text-primary"
                                                />
                                                <span className="w-12 text-center border border-border py-2 bg-background font-mono text-sm">{scanConfig.strategySize || 50}</span>
                                            </div>
                                            <p className="text-xs text-text-secondary mt-2">DeepSeek will generate this many buyer-intent prompts during onboarding.</p>
                                        </div>
                                    </div>

                                    <div className="border-t border-border pt-6">
                                        <h3 className="text-sm font-bold text-text-primary mb-4">Execution Limits (Testing)</h3>
                                        <div>
                                            <label className="block text-xs font-mono text-text-secondary mb-2 uppercase">Max Prompts Per Scan</label>
                                            <div className="flex items-center gap-4">
                                                <input
                                                    type="range"
                                                    min="1"
                                                    max="200"
                                                    value={scanConfig.promptsPerModel || 50}
                                                    onChange={(e) => setScanConfig((prev: any) => ({ ...prev, promptsPerModel: parseInt(e.target.value) }))}
                                                    className="flex-1 h-2 bg-surface border border-border rounded-lg appearance-none cursor-pointer accent-yellow-500"
                                                />
                                                <span className="w-12 text-center border border-border py-2 bg-background font-mono text-sm">{scanConfig.promptsPerModel || 50}</span>
                                            </div>
                                            <p className="text-xs text-text-secondary mt-2">
                                                Limit execution for testing. Set to max ({scanConfig.strategySize}) to run full strategy.
                                            </p>
                                        </div>
                                    </div>

                                    <div className="mt-6 p-4 bg-yellow-500/10 border border-yellow-500/30">
                                        <p className="text-xs text-yellow-400">
                                            <strong>Note:</strong> After changing settings, regenerate your strategy from the onboarding page to apply new prompt counts.
                                        </p>
                                    </div>
                                </div>
                            </div>

                            {/* Action Bar */}
                            <div className="flex justify-end pt-4 border-t border-border">
                                <button type="button" onClick={() => router.push('/dashboard')} className="mr-4 px-6 py-3 text-sm font-bold text-text-secondary hover:text-text-primary">
                                    Cancel
                                </button>
                                <button type="submit" disabled={saving}
                                    className="bg-text-primary text-background px-8 py-3 text-sm font-bold hover:bg-white transition-colors disabled:opacity-50">
                                    {saving ? "Saving Changes..." : "Save Configuration"}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            </div>
            <Footer />
        </div>
    );
}
