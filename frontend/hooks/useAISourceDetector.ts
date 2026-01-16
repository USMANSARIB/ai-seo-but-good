"use client";

import { useEffect, useState } from 'react';

export const AI_SOURCES = [
    'ChatGPT / OpenAI',
    'Perplexity.ai',
    'Google Gemini',
    'Claude / Anthropic',
    'Bing Chat / Copilot',
    'SearchGPT'
];

export const useAISourceDetector = () => {
    const [isDirectTraffic, setIsDirectTraffic] = useState(false);
    const [suggestedSources, setSuggestedSources] = useState<string[]>([]);
    const [detectedModel, setDetectedModel] = useState<string | null>(null);

    useEffect(() => {
        // 1. Check Referrer
        const referrer = document.referrer;
        const isDirect = !referrer || referrer === '';

        setIsDirectTraffic(isDirect);

        // 2. Logic: If Direct, prioritize AI sources in the dropdown
        if (isDirect) {
            setSuggestedSources([...AI_SOURCES, 'Google Search', 'LinkedIn', 'Friend/Colleague']);

            // Feature: Check if URL has a specific UTM/Promo code that maps to AI
            // e.g. ?utm_source=ai_promo or matching an ID from localStorage if we had correlation
            const params = new URLSearchParams(window.location.search);
            if (params.get('utm_source') === 'ai_model') {
                const model = params.get('utm_medium'); // e.g. 'perplexity'
                if (model) setDetectedModel(model);
            }
        } else {
            // Standard ordering
            setSuggestedSources(['Google Search', 'LinkedIn', 'Friend/Colleague', ...AI_SOURCES]);
        }
    }, []);

    return {
        isDirectTraffic,
        suggestedSources,
        detectedModel
    };
};
