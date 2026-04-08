// Server Component — importa e compõe as seções
import { Navbar }          from "@/components/features/landing/Navbar";
import { HeroSection }     from "@/components/features/landing/HeroSection";
import { FeaturesSection } from "@/components/features/landing/FeaturesSection";
import { AboutSection }    from "@/components/features/landing/AboutSection";
import { ContactSection }  from "@/components/features/landing/ContactSection";
import { Footer }          from "@/components/features/landing/Footer";

export default function LandingPage() {
  return (
    <main>
      <Navbar />
      <HeroSection />
      <FeaturesSection />
      <AboutSection />
      <ContactSection />
      <Footer />
    </main>
  );
}