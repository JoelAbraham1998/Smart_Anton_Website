import { Component } from "@/components/ui/background-gradient-glow";
import { Sparkles, ArrowRight, Layers, ShieldCheck, Zap } from "lucide-react";

export default function DemoOne() {
  return (
    <Component>
      <main className="flex flex-col items-center justify-center min-h-screen px-4 py-16 text-center">
        {/* Subtle pill badge */}
        <div className="inline-flex items-center gap-2 px-4 py-1.5 mb-8 rounded-full bg-white/70 backdrop-blur-md border border-purple-200/60 shadow-sm text-xs font-semibold text-purple-900">
          <Sparkles className="w-3.5 h-3.5 text-purple-600" />
          <span>Aurora Dream Corner Whispers</span>
        </div>

        {/* Hero Title */}
        <h1 className="max-w-4xl text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 leading-[1.15] mb-6">
          Elevate Your UI with Radiant <span className="bg-gradient-to-r from-purple-600 via-pink-600 to-amber-500 bg-clip-text text-transparent">Aurora Gradients</span>
        </h1>

        {/* Hero Subtitle */}
        <p className="max-w-2xl text-base sm:text-lg text-slate-700/80 mb-10 leading-relaxed font-medium">
          A high-performance glowing backdrop blending radial auroras and warm dusk pastels. Fully responsive and ready to drop into any shadcn / Tailwind project.
        </p>

        {/* Action Buttons */}
        <div className="flex flex-wrap items-center justify-center gap-4 mb-14">
          <button className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-slate-900 text-white font-semibold text-sm shadow-lg shadow-purple-500/20 hover:bg-slate-800 transition-all hover:-translate-y-0.5">
            Get Started
            <ArrowRight className="w-4 h-4" />
          </button>
          <button className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-white/80 backdrop-blur-md text-slate-800 font-semibold text-sm border border-slate-200/80 shadow-sm hover:bg-white transition-all hover:-translate-y-0.5">
            Explore Showcase
          </button>
        </div>

        {/* Showcase Image with Unsplash Stock Visual */}
        <div className="relative w-full max-w-4xl rounded-2xl overflow-hidden shadow-2xl border border-white/60 bg-white/40 backdrop-blur-sm p-2 mb-12">
          <img
            src="https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=1600&q=80"
            alt="Modern Dashboard Analytics Preview"
            className="w-full h-auto rounded-xl object-cover max-h-[460px]"
          />
        </div>

        {/* Feature Highlights */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 max-w-3xl w-full text-left">
          <div className="p-5 rounded-xl bg-white/60 backdrop-blur-md border border-white/80 shadow-sm">
            <Zap className="w-6 h-6 text-purple-600 mb-3" />
            <h3 className="font-bold text-slate-900 text-sm mb-1">Zero Overhead</h3>
            <p className="text-xs text-slate-600 leading-relaxed">Pure CSS radial gradients with zero heavy shader libraries or runtime lag.</p>
          </div>
          <div className="p-5 rounded-xl bg-white/60 backdrop-blur-md border border-white/80 shadow-sm">
            <Layers className="w-6 h-6 text-pink-600 mb-3" />
            <h3 className="font-bold text-slate-900 text-sm mb-1">Layered Aurora</h3>
            <p className="text-xs text-slate-600 leading-relaxed">Multi-point ambient glow mapped to 4 dynamic corners with soft falls.</p>
          </div>
          <div className="p-5 rounded-xl bg-white/60 backdrop-blur-md border border-white/80 shadow-sm">
            <ShieldCheck className="w-6 h-6 text-indigo-600 mb-3" />
            <h3 className="font-bold text-slate-900 text-sm mb-1">Tailwind Native</h3>
            <p className="text-xs text-slate-600 leading-relaxed">Seamlessly integrates with shadcn UI, Radix primitives, and Tailwind CSS.</p>
          </div>
        </div>
      </main>
    </Component>
  );
}
