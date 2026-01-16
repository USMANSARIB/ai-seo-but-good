import Link from "next/link";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";

export default function Home() {
  return (
    <div className="min-h-screen bg-background text-foreground font-[family-name:var(--font-sans)]">
      <Navbar />

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-6">
        <div className="max-w-5xl mx-auto text-center">
          <div className="inline-block mb-6 px-4 py-1 border border-border bg-surface text-xs font-mono text-text-secondary">
            GENERATIVE ENGINE OPTIMIZATION (GEO)
          </div>
          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-bold tracking-tight text-text-primary mb-6">
            The Operating System
            <br />
            <span className="text-text-secondary">for the AI Era.</span>
          </h1>
          <p className="text-lg text-text-secondary max-w-2xl mx-auto mb-10">
            Don't just track rankings. Control how ChatGPT, Perplexity, and Gemini perceive your brand.
            From Hallucination Correction to Revenue Attribution—all in one dashboard.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/onboarding"
              className="bg-text-primary text-background px-8 py-4 text-sm font-bold hover:bg-white transition-colors"
            >
              Start Tracking →
            </Link>
            <Link
              href="/demo"
              className="border border-border text-text-primary px-8 py-4 text-sm font-bold hover:bg-surface transition-colors"
            >
              View Live Demo
            </Link>
          </div>
        </div>
      </section>

      {/* Stats Bar */}
      <section className="border-y border-border bg-surface/50 py-8">
        <div className="max-w-5xl mx-auto px-6 grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
          <div>
            <div className="text-3xl font-bold text-text-primary">7</div>
            <div className="text-xs text-text-secondary font-mono mt-1">INTELLIGENCE ENGINES</div>
          </div>
          <div>
            <div className="text-3xl font-bold text-text-primary">3</div>
            <div className="text-xs text-text-secondary font-mono mt-1">MAJOR MODELS</div>
          </div>
          <div>
            <div className="text-3xl font-bold text-text-primary">ROI</div>
            <div className="text-xs text-text-secondary font-mono mt-1">REVENUE ATTRIBUTION</div>
          </div>
          <div>
            <div className="text-3xl font-bold text-text-primary">100%</div>
            <div className="text-xs text-text-secondary font-mono mt-1">HALLUCINATION CHECK</div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20 px-6">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-text-primary mb-4">
              What You Get
            </h2>
            <p className="text-text-secondary max-w-xl mx-auto">
              Everything you need to understand and improve your AI visibility.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Feature 1: Persona */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">🎭</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Persona Intelligence
              </h3>
              <p className="text-sm text-text-secondary">
                Don't just prompt. Simulate. Test your brand against "The Skeptic", "The CTO", and "The Bargain Hunter" to see who AI recommends to whom.
              </p>
            </div>

            {/* Feature 2: Ground Truth */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">🛡️</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Ground Truth Vault
              </h3>
              <p className="text-sm text-text-secondary">
                Stop AI hallucinations. Our RAG engine detects false pricing or features in AI responses and generates "Correction Patches" instantly.
              </p>
            </div>

            {/* Feature 3: Attribution */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">💸</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Revenue Attribution
              </h3>
              <p className="text-sm text-text-secondary">
                Solve the "Dark Funnel". Correlate AI citations with Direct Traffic spikes to measure exactly how much revenue ChatGPT is driving.
              </p>
            </div>

            {/* Feature 4: Invisible Opponents */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">👻</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Invisible Competitors
              </h3>
              <p className="text-sm text-text-secondary">
                Your rival isn't who you think. Discover the Reddit threads, docs, and niche blogs that AI cites more than your official site.
              </p>
            </div>

            {/* Feature 5: Content Authority */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">📹</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Multimodal Audit
              </h3>
              <p className="text-sm text-text-secondary">
                AI reads video and images too. Score your YouTube transcripts and infographics for "Information Gain" to ensure they get cited.
              </p>
            </div>

            {/* Feature 6: Community Trust */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">🤝</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Community Consensus
              </h3>
              <p className="text-sm text-text-secondary">
                Monitor the "Jury". Track sentiment on Reddit & Quora to ensure the community consensus matches your official narrative.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 px-6 border-t border-border bg-surface/30">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-text-primary mb-4">
              How It Works
            </h2>
            <p className="text-text-secondary max-w-xl mx-auto">
              From setup to insights in under 24 hours.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div className="text-center">
              <div className="w-12 h-12 border border-border bg-surface flex items-center justify-center mx-auto mb-4 text-lg font-bold text-text-primary">
                1
              </div>
              <h4 className="font-bold text-text-primary mb-2">Add Your Brand</h4>
              <p className="text-sm text-text-secondary">
                Enter your brand, industry, and up to 3 competitors.
              </p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 border border-border bg-surface flex items-center justify-center mx-auto mb-4 text-lg font-bold text-text-primary">
                2
              </div>
              <h4 className="font-bold text-text-primary mb-2">We Scan AI</h4>
              <p className="text-sm text-text-secondary">
                Our system queries GPT, Gemini, Perplexity with 200+ buyer-intent prompts.
              </p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 border border-border bg-surface flex items-center justify-center mx-auto mb-4 text-lg font-bold text-text-primary">
                3
              </div>
              <h4 className="font-bold text-text-primary mb-2">Extract Insights</h4>
              <p className="text-sm text-text-secondary">
                We analyze mentions, citations, and competitive dynamics.
              </p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 border border-border bg-surface flex items-center justify-center mx-auto mb-4 text-lg font-bold text-text-primary">
                4
              </div>
              <h4 className="font-bold text-text-primary mb-2">Take Action</h4>
              <p className="text-sm text-text-secondary">
                Get your SoM score and specific recommendations to improve.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Pricing Section */}
      <section id="pricing" className="py-20 px-6">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-text-primary mb-4">
              Simple Pricing
            </h2>
            <p className="text-text-secondary max-w-xl mx-auto">
              Start free. Scale as you grow.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Starter */}
            <div className="border border-border bg-surface p-6 flex flex-col">
              <div className="mb-6">
                <h3 className="text-lg font-bold text-text-primary">Starter</h3>
                <p className="text-sm text-text-secondary mt-1">For individual founders</p>
              </div>
              <div className="mb-6">
                <span className="text-4xl font-bold text-text-primary">$99</span>
                <span className="text-text-secondary">/month</span>
              </div>
              <ul className="space-y-3 mb-8 flex-grow">
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Basic Persona Scans
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> 3 AI models
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Ground Truth Vault (Lite)
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Weekly reports
                </li>
              </ul>
              <Link
                href="/onboarding"
                className="w-full border border-border text-text-primary py-3 text-center text-sm font-bold hover:bg-surface-hover transition-colors"
              >
                Get Started
              </Link>
            </div>

            {/* Growth - Highlighted */}
            <div className="border-2 border-text-primary bg-surface p-6 flex flex-col relative">
              <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-text-primary text-background px-3 py-1 text-xs font-bold">
                POPULAR
              </div>
              <div className="mb-6">
                <h3 className="text-lg font-bold text-text-primary">Growth</h3>
                <p className="text-sm text-text-secondary mt-1">For growing teams</p>
              </div>
              <div className="mb-6">
                <span className="text-4xl font-bold text-text-primary">$499</span>
                <span className="text-text-secondary">/month</span>
              </div>
              <ul className="space-y-3 mb-8 flex-grow">
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Advanced Persona Logic
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Full Ground Truth Vault
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Revenue Attribution Bridge
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Community Trust Monitor
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Daily Intelligence Scans
                </li>
              </ul>
              <Link
                href="/onboarding"
                className="w-full bg-text-primary text-background py-3 text-center text-sm font-bold hover:bg-white transition-colors"
              >
                Start Free Trial
              </Link>
            </div>

            {/* Enterprise */}
            <div className="border border-border bg-surface p-6 flex flex-col">
              <div className="mb-6">
                <h3 className="text-lg font-bold text-text-primary">Enterprise</h3>
                <p className="text-sm text-text-secondary mt-1">For agencies & large teams</p>
              </div>
              <div className="mb-6">
                <span className="text-4xl font-bold text-text-primary">Custom</span>
              </div>
              <ul className="space-y-3 mb-8 flex-grow">
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Unlimited prompts
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> All AI models
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Unlimited competitors
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Real-time scans
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> White-label reports
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Dedicated support
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> API access
                </li>
              </ul>
              <Link
                href="/contact"
                className="w-full border border-border text-text-primary py-3 text-center text-sm font-bold hover:bg-surface-hover transition-colors"
              >
                Contact Sales
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-6 border-t border-border bg-surface/30">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="text-3xl font-bold text-text-primary mb-4">
            Stop Losing to Competitors You Can't See
          </h2>
          <p className="text-text-secondary mb-8">
            AI is choosing winners right now. Find out if it's choosing you.
          </p>
          <Link
            href="/onboarding"
            className="inline-block bg-text-primary text-background px-8 py-4 text-sm font-bold hover:bg-white transition-colors"
          >
            Start Your Free Scan →
          </Link>
        </div>
      </section>

      <Footer />
    </div>
  );
}
