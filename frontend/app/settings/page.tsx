"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";

export default function SettingsPage() {
    const router = useRouter();
    const [formData, setFormData] = useState({
        brandName: "",
        website: "",
        productCategory: "",
        industry: "saas",
        region: "global",
        competitors: ["", "", ""]
    });
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);

    useEffect(() => {
        fetch("http://127.0.0.1:8000/config")
            .then(res => res.json())
            .then(data => {
                if (data.org_id) {
                    const myBrand = data.brands.find((b: any) => !b.is_competitor);
                    const comps = data.brands.filter((b: any) => b.is_competitor).map((b: any) => b.name);

                    setFormData({
                        brandName: myBrand?.name || "",
                        website: "", // TODO: Fetch from brand domain if stored
                        productCategory: "",
                        industry: "saas",
                        region: "global",
                        competitors: [...comps, "", "", ""].slice(0, 3)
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

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setSaving(true);

        try {
            const res = await fetch("http://127.0.0.1:8000/onboarding", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(formData)
            });

            if (!res.ok) throw new Error("Failed to save settings");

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
                <div className="max-w-2xl mx-auto">
                    <h1 className="text-2xl font-bold text-text-primary mb-8">Brand Settings</h1>

                    <form onSubmit={handleSubmit} className="border border-border bg-surface p-8 space-y-6">
                        <div>
                            <label className="block text-sm font-bold text-text-primary mb-2">Brand Name</label>
                            <input
                                type="text"
                                value={formData.brandName}
                                onChange={(e) => handleInputChange("brandName", e.target.value)}
                                className="w-full bg-background border border-border px-4 py-3 text-white focus:outline-none focus:border-text-primary"
                                required
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-bold text-text-primary mb-2">Website</label>
                            <input
                                type="text"
                                value={formData.website}
                                onChange={(e) => handleInputChange("website", e.target.value)}
                                className="w-full bg-background border border-border px-4 py-3 text-white focus:outline-none focus:border-text-primary"
                                placeholder="example.com"
                            />
                        </div>

                        <div>
                            <h3 className="text-sm font-bold text-text-primary mb-4">Competitors</h3>
                            <div className="space-y-3">
                                {formData.competitors.map((comp, i) => (
                                    <input
                                        key={i}
                                        type="text"
                                        value={comp}
                                        onChange={(e) => handleCompetitorChange(i, e.target.value)}
                                        className="w-full bg-background border border-border px-4 py-2 text-white focus:outline-none focus:border-text-primary"
                                        placeholder={`Competitor ${i + 1}`}
                                    />
                                ))}
                            </div>
                        </div>

                        <div className="pt-4">
                            <button
                                type="submit"
                                disabled={saving}
                                className="bg-text-primary text-background px-8 py-3 text-sm font-bold hover:bg-white transition-colors disabled:opacity-50"
                            >
                                {saving ? "Saving..." : "Save Changes"}
                            </button>
                        </div>
                    </form>
                </div>
            </div>
            <Footer />
        </div>
    );
}
