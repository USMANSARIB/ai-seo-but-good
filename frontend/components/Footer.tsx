import Link from "next/link";

export default function Footer() {
    return (
        <footer className="border-t border-border bg-surface/50 mt-20">
            <div className="max-w-7xl mx-auto px-6 py-12">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
                    {/* Brand */}
                    <div className="md:col-span-2">
                        <div className="flex items-center gap-2 mb-4">
                            <div className="w-8 h-8 bg-text-primary flex items-center justify-center">
                                <span className="text-background font-bold text-sm">MS</span>
                            </div>
                            <span className="font-mono text-sm tracking-wide text-text-primary">ModelScope AI</span>
                        </div>
                        <p className="text-text-secondary text-sm max-w-xs">
                            The Google Search Console for AI. Measure how LLMs recommend your brand.
                        </p>
                        <p className="text-text-secondary text-xs mt-4 font-mono">
                            SYSTEM STATUS: OPERATIONAL
                        </p>
                    </div>

                    {/* Product */}
                    <div>
                        <h4 className="text-sm font-bold text-text-primary mb-4">Product</h4>
                        <ul className="space-y-2">
                            <li>
                                <Link href="/#features" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                                    Features
                                </Link>
                            </li>
                            <li>
                                <Link href="/#pricing" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                                    Pricing
                                </Link>
                            </li>
                            <li>
                                <Link href="/dashboard" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                                    Dashboard
                                </Link>
                            </li>
                        </ul>
                    </div>

                    {/* Company */}
                    <div>
                        <h4 className="text-sm font-bold text-text-primary mb-4">Company</h4>
                        <ul className="space-y-2">
                            <li>
                                <Link href="/about" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                                    About
                                </Link>
                            </li>
                            <li>
                                <Link href="/privacy" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                                    Privacy
                                </Link>
                            </li>
                            <li>
                                <Link href="/terms" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                                    Terms
                                </Link>
                            </li>
                        </ul>
                    </div>
                </div>

                <div className="border-t border-border mt-8 pt-8 flex flex-col sm:flex-row justify-between items-center gap-4">
                    <p className="text-xs text-text-secondary font-mono">
                        © 2026 ModelScope AI. All rights reserved.
                    </p>
                    <p className="text-xs text-text-secondary font-mono">
                        Built for the AI-first discovery era.
                    </p>
                </div>
            </div>
        </footer>
    );
}
