'use client';

import React from 'react';
import Link from 'next/link';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import Navigation from '@/components/ui/navigation';
import { 
  UserCheck, 
  Users, 
  BarChart3, 
  Phone, 
  MessageSquare,
  TrendingUp,
  Shield,
  Zap,
  Clock,
  HeadphonesIcon,
  ArrowRight,
  Sparkles
} from 'lucide-react';

const features = [
  {
    title: 'AI-Powered Agent Desktop',
    description: 'Intelligent workspace with real-time assistance, sentiment analysis, and automated workflows',
    icon: UserCheck,
    href: '/agent',
    color: 'from-blue-500 to-blue-600',
    demo: '/demo'
  },
  {
    title: 'Customer Self-Service Portal',
    description: 'Multi-channel conversational AI with seamless agent handoff and personalized experiences',
    icon: Users,
    href: '/customer',
    color: 'from-green-500 to-green-600',
    demo: '/customer'
  },
  {
    title: 'Supervisor Dashboard',
    description: 'Real-time monitoring, coaching insights, and performance analytics with predictive recommendations',
    icon: BarChart3,
    href: '/supervisor',
    color: 'from-purple-500 to-purple-600',
    demo: '/supervisor'
  }
];

const capabilities = [
  {
    icon: MessageSquare,
    title: 'Omnichannel Support',
    description: 'Seamless experience across voice, chat, email, and video channels'
  },
  {
    icon: Sparkles,
    title: 'Advanced AI Analytics',
    description: 'Real-time sentiment analysis and predictive customer insights'
  },
  {
    icon: TrendingUp,
    title: 'Performance Optimization',
    description: 'Automated coaching and performance tracking for continuous improvement'
  },
  {
    icon: Shield,
    title: 'Enterprise Security',
    description: 'Bank-grade security with compliance monitoring and data protection'
  },
  {
    icon: Zap,
    title: 'Intelligent Automation',
    description: 'Smart routing, auto-responses, and workflow optimization'
  },
  {
    icon: Clock,
    title: '24/7 Operations',
    description: 'Round-the-clock AI assistance with global support capabilities'
  }
];

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-blue-900 via-blue-800 to-indigo-800 text-white">
        <div className="absolute inset-0 bg-black/20"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 lg:py-32">
          <div className="text-center max-w-4xl mx-auto">
            <h1 className="text-4xl md:text-6xl font-bold mb-6 leading-tight">
              Next-Generation <span className="text-blue-300">AI-Powered</span><br />
              Contact Center Platform
            </h1>
            <p className="text-xl md:text-2xl text-blue-100 mb-8 leading-relaxed">
              Transform customer experiences with intelligent automation, real-time insights, 
              and seamless omnichannel support powered by enterprise-grade AI.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/demo">
                <Button size="lg" className="bg-white text-blue-900 hover:bg-blue-50 px-8 py-4 text-lg font-semibold">
                  <Phone className="w-5 h-5 mr-2" />
                  Try Interactive Demo
                </Button>
              </Link>
              <Link href="/agent">
                <Button size="lg" variant="outline" className="border-white text-white hover:bg-white/10 px-8 py-4 text-lg font-semibold">
                  <ArrowRight className="w-5 h-5 mr-2" />
                  Explore Features
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Main Features Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Complete Contact Center Solution
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Empower your team with AI-driven tools designed for agents, customers, and supervisors
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            {features.map((feature, index) => {
              const Icon = feature.icon;
              return (
                <Card key={index} className="group hover:shadow-xl transition-all duration-300 border-0 shadow-lg">
                  <CardHeader className="pb-4">
                    <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${feature.color} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                      <Icon className="w-6 h-6 text-white" />
                    </div>
                    <CardTitle className="text-xl font-bold text-gray-900">
                      {feature.title}
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="pt-0">
                    <p className="text-gray-600 mb-6 leading-relaxed">
                      {feature.description}
                    </p>
                    <div className="flex gap-3">
                      <Link href={feature.href} className="flex-1">
                        <Button className="w-full" variant="outline">
                          Explore
                          <ArrowRight className="w-4 h-4 ml-2" />
                        </Button>
                      </Link>
                      <Link href={feature.demo}>
                        <Button size="sm" className={`bg-gradient-to-r ${feature.color} text-white hover:opacity-90`}>
                          Demo
                        </Button>
                      </Link>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
      </section>

      {/* Capabilities Grid */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Powerful AI Capabilities
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Built-in intelligence that transforms every customer interaction
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {capabilities.map((capability, index) => {
              const Icon = capability.icon;
              return (
                <div key={index} className="flex items-start space-x-4 p-6 bg-white rounded-xl shadow-sm hover:shadow-md transition-shadow">
                  <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center flex-shrink-0">
                    <Icon className="w-6 h-6 text-blue-600" />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      {capability.title}
                    </h3>
                    <p className="text-gray-600 leading-relaxed">
                      {capability.description}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-to-r from-indigo-600 to-blue-600 text-white">
        <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl md:text-4xl font-bold mb-6">
            Ready to Transform Your Contact Center?
          </h2>
          <p className="text-xl text-blue-100 mb-8">
            Experience the future of customer service with our comprehensive AI platform
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link href="/demo">
              <Button size="lg" className="bg-white text-blue-600 hover:bg-blue-50 px-8 py-4 text-lg font-semibold">
                <HeadphonesIcon className="w-5 h-5 mr-2" />
                Start Free Demo
              </Button>
            </Link>
            <Link href="/agent">
              <Button size="lg" variant="outline" className="border-white text-white hover:bg-white/10 px-8 py-4 text-lg font-semibold">
                View All Features
                <ArrowRight className="w-5 h-5 ml-2" />
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-300 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center mb-4 md:mb-0">
              <div className="w-8 h-8 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-lg flex items-center justify-center">
                <Phone className="w-5 h-5 text-white" />
              </div>
              <span className="ml-3 text-xl font-bold text-white">
                Contact Center AI
              </span>
            </div>
            <div className="flex space-x-6">
              <Link href="/agent" className="hover:text-white transition-colors">
                Agent Desktop
              </Link>
              <Link href="/customer" className="hover:text-white transition-colors">
                Customer Portal
              </Link>
              <Link href="/supervisor" className="hover:text-white transition-colors">
                Supervisor Dashboard
              </Link>
            </div>
          </div>
          <div className="mt-8 pt-8 border-t border-gray-800 text-center text-sm text-gray-400">
            © 2024 Enterprise Contact Center AI. Powered by advanced artificial intelligence.
          </div>
        </div>
      </footer>
    </div>
  );
}
