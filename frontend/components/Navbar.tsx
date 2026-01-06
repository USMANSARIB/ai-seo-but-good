"use client";

import Link from "next/link";

export default function Navbar() {
    return (
        <nav className="fixed top-0 left-0 right-0 z-50 border-b border-border bg-background/80 backdrop-blur-md">
            <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
                {/* Logo */}
                <Link href="/" className="flex items-center gap-2 hover:opacity-80 transition-opacity">
                    <div className="w-8 h-8 bg-text-primary flex items-center justify-center">
                        <span className="text-background font-bold text-sm">MS</span>
                    </div>
                    <span className="font-mono text-sm tracking-wide text-text-primary">ModelScope AI</span>
                </Link>

                {/* Navigation Links */}
                <div className="hidden md:flex items-center gap-8">
                    <Link href="/#features" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                        Features
                    </Link>
                    <Link href="/#pricing" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                        Pricing
                    </Link>
                    <Link href="/dashboard" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                        Dashboard
                    </Link>
                    <Link href="/action-center" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                        Action Center
                    </Link>
                    <Link href="/revenue" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                        Revenue <span className="text-[10px] bg-green-500/20 text-green-500 px-1 ml-1 rounded">NEW</span>
                    </Link>
                    <Link href="/analysis" className="text-sm text-text-secondary hover:text-text-primary transition-colors">
                        Analysis <span className="text-[10px] bg-text-primary text-background px-1 ml-1 rounded">BETA</span>
                    </Link>
                </div>

                {/* CTA */}
                <div className="flex items-center gap-4">
                    <Link
                        href="/dashboard"
                        className="hidden sm:block text-sm text-text-secondary hover:text-text-primary transition-colors"
                    >
                        Sign In
                    </Link>
                    <Link
                        href="/onboarding"
                        className="bg-text-primary text-background px-4 py-2 text-sm font-bold hover:bg-white transition-colors"
                    >
                        Start Free
                    </Link>
                </div>
            </div>
        </nav>
    );
}
