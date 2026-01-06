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
            SHARE OF MODEL ANALYTICS
          </div>
          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-bold tracking-tight text-text-primary mb-6">
            The Google Search Console
            <br />
            <span className="text-text-secondary">for AI Recommendations.</span>
          </h1>
          <p className="text-lg text-text-secondary max-w-2xl mx-auto mb-10">
            Measure how often GPT, Gemini, and Perplexity recommend your brand.
            Understand why competitors win. Take back your AI visibility.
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
            <div className="text-3xl font-bold text-text-primary">3</div>
            <div className="text-xs text-text-secondary font-mono mt-1">AI MODELS TRACKED</div>
          </div>
          <div>
            <div className="text-3xl font-bold text-text-primary">200+</div>
            <div className="text-xs text-text-secondary font-mono mt-1">PROMPTS / SCAN</div>
          </div>
          <div>
            <div className="text-3xl font-bold text-text-primary">Real-time</div>
            <div className="text-xs text-text-secondary font-mono mt-1">VISIBILITY METRICS</div>
          </div>
          <div>
            <div className="text-3xl font-bold text-text-primary">Why</div>
            <div className="text-xs text-text-secondary font-mono mt-1">COMPETITOR WINS</div>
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
            {/* Feature 1 */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">📊</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Share of Model (SoM)
              </h3>
              <p className="text-sm text-text-secondary">
                Know exactly what % of AI responses recommend you vs competitors across GPT, Gemini, Perplexity.
              </p>
            </div>

            {/* Feature 2 */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">🔍</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Competitive Reasoning
              </h3>
              <p className="text-sm text-text-secondary">
                Understand WHY competitors win. See what AI cites for them and what narratives you're missing.
              </p>
            </div>

            {/* Feature 3 */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">📈</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Historical Tracking
              </h3>
              <p className="text-sm text-text-secondary">
                Track changes over time. See if your content improvements are moving the needle.
              </p>
            </div>

            {/* Feature 4 */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">🎯</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Buyer-Intent Focus
              </h3>
              <p className="text-sm text-text-secondary">
                We test prompts that buyers actually ask: "Best X", "X alternatives", "X for teams".
              </p>
            </div>

            {/* Feature 5 */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">💡</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Actionable Insights
              </h3>
              <p className="text-sm text-text-secondary">
                Get specific recommendations: "Create pricing page", "Add GitHub presence", "Address Reddit gap".
              </p>
            </div>

            {/* Feature 6 */}
            <div className="border border-border bg-surface p-6 hover:bg-surface-hover transition-colors">
              <div className="w-10 h-10 border border-border flex items-center justify-center mb-4">
                <span className="text-lg">🏢</span>
              </div>
              <h3 className="text-lg font-bold text-text-primary mb-2">
                Executive Reports
              </h3>
              <p className="text-sm text-text-secondary">
                Share-ready dashboards for leadership. No technical jargon, just visibility metrics that matter.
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
                  <span className="text-green-500">✓</span> 100 prompts/month
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> 3 AI models
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> 3 competitors
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Weekly scans
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Basic insights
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
                  <span className="text-green-500">✓</span> 1,000 prompts/month
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> 3 AI models
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> 5 competitors
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Daily scans
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Competitive reasoning
                </li>
                <li className="flex items-center gap-2 text-sm text-text-secondary">
                  <span className="text-green-500">✓</span> Historical tracking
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
