import { useEffect, useState } from "react";
import GalleryPartnerGrid from "./components/GalleryPartnerGrid";
import GalleryExplorePage from "./components/GalleryExplorePage";
import GalleryStoryDetailPage from "./components/GalleryStoryDetailPage";
import PublicPartnerProfile from "./components/PublicPartnerProfile";
import GalleryStoryEditor from "./components/GalleryStoryEditor";
import GalleryEditorialDashboard from "./components/GalleryEditorialDashboard";
import PartnerDiscovery from "./components/PartnerDiscovery";
import DestinationExplorer from "./components/DestinationExplorer";
import HomeDestinationPreview from "./components/HomeDestinationPreview";
import SocialTravelPromotion from "./components/SocialTravelPromotion";
import VoiceOver from "./components/VoiceOver";
import "./components/voice-over.css";
import CustomerAccount from "./components/CustomerAccount";
import PasswordResetPage from "./components/PasswordResetPage";
import PartnerVerificationWorkspace from "./components/PartnerVerificationWorkspace";
import SitePages from "./components/SitePages";
import HelpPages from "./components/HelpPages";
import WishlistPage from "./components/WishlistPage";
import PrivacyCentre from "./components/PrivacyCentre";
import "./components/destination-explorer.css";
import { ArrowRight, Compass, Globe2, Heart, MapPin } from "lucide-react";

const categories = [
  { title: "Romance & Couples", text: "Make time for two.", image: "https://images.unsplash.com/photo-1516589178581-6cd7833ae3b2?auto=format&fit=crop&w=900&q=85", position: "center 48%" },
  { title: "Wellness & Rejuvenation", text: "Slow down. Feel renewed.", image: "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=900&q=85", position: "center 50%" },
  { title: "Adventure & Exploration", text: "Find your next great view.", image: "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=900&q=85", position: "center 50%" },
  { title: "Family & Togetherness", text: "More moments, shared.", image: "https://images.unsplash.com/photo-1511895426328-dc8714191300?auto=format&fit=crop&w=900&q=85", position: "center 45%" },
  { title: "Heritage & Culture", text: "Discover stories and traditions.", image: "https://images.unsplash.com/photo-1518998053901-5348d3961a04?auto=format&fit=crop&w=900&q=85", position: "center 50%" },
  { title: "Business Class", text: "Connect beyond the boardroom.", image: "https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=900&q=85", position: "center 50%" },
  { title: "Friends & Social Getaways", text: "Good company. New memories.", image: "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?auto=format&fit=crop&w=900&q=85", position: "center 45%" },
  { title: "Luxury & Exclusive Escapes", text: "A little extraordinary.", image: "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=900&q=85", position: "center 50%" },
  { title: "Road Trips & Discovery", text: "Let the journey surprise you.", image: "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=900&q=85", position: "center 50%" },
  { title: "Seasonal & Holiday Specials", text: "Find a reason to get away.", image: "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=900&q=85", position: "center 50%" },
  { title: "Group Adventures & Shared Experiences", text: "Explore more, together.", image: "https://images.unsplash.com/photo-1551632811-561732d1e306?auto=format&fit=crop&w=900&q=85", position: "center 52%" },
  { title: "Solo Travel & Self-Discovery", text: "Take the trip your way.", image: "https://images.unsplash.com/photo-1500534623283-312aade485b7?auto=format&fit=crop&w=900&q=85", position: "center 50%" },
];

const heroSlides = [
  { title: "Beach & Island Escapes", caption: "Find your space beside the water.", image: "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=2000&q=85", position: "center 54%" },
  { title: "Safari & Wildlife", caption: "Get closer to the wild.", image: "https://images.unsplash.com/photo-1516026672322-bc52d61a55d5?auto=format&fit=crop&w=2000&q=85", position: "center 48%" },
  { title: "Adventure & Outdoors", caption: "Take the scenic route. Find a new view.", image: "https://images.unsplash.com/photo-1551632811-561732d1e306?auto=format&fit=crop&w=2000&q=85", position: "center 52%" },
  { title: "City & Culture", caption: "Discover the stories behind every destination.", image: "https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=2000&q=85", position: "center 55%" },
  { title: "Luxury & Romantic Retreats", caption: "Make time for something special.", image: "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=2000&q=85", position: "center 55%" },
  { title: "Road Trips & Group Getaways", caption: "Good company. New places. Shared memories.", image: "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=2000&q=85", position: "center 55%" },
];

function HeroSlideshow() {
  const [activeSlide, setActiveSlide] = useState(0);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    if (paused || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = window.setInterval(() => {
      setActiveSlide((current) => (current + 1) % heroSlides.length);
    }, 6500);
    return () => window.clearInterval(timer);
  }, [paused]);

  const showSlide = (index: number) => setActiveSlide((index + heroSlides.length) % heroSlides.length);
  const active = heroSlides[activeSlide];

  return (
    <section
      className="hero hero-slideshow"
      id="discover"
      aria-label="Discover getaway experiences"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)}
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setPaused(false);
      }}
    >
      <div className="hero-slides" aria-hidden="true">
        {heroSlides.map((slide, index) => (
          <img
            className={`hero-slide-image${index === activeSlide ? " is-active" : ""}`}
            key={slide.title}
            src={slide.image}
            alt=""
            style={{ objectPosition: slide.position }}
            loading={index === 0 ? "eager" : "lazy"}
          />
        ))}
      </div>
      <div className="hero-shade" aria-hidden="true" />
      <div className="hero-content">
        <p className="eyebrow"><Globe2 size={15} /> SOUTH AFRICA, OPEN TO DISCOVERY</p>
        <p className="hero-category" aria-live="polite">{active.title}<span>{active.caption}</span></p>
        <h1>Escape the ordinary.<br /><span>Experience more.</span></h1>
        <p className="hero-copy">Your next unforgettable getaway is closer than you think.</p>
        <div className="hero-actions"><a className="primary-button" href="#trips">Explore trips <ArrowRight size={17} /></a><a className="secondary-button" href="/account">Plan your getaway</a></div>
      </div>
      <div className="hero-controls" aria-label="Choose a getaway background">
        <div className="hero-dots">
          {heroSlides.map((slide, index) => (
            <button
              key={slide.title}
              type="button"
              className={index === activeSlide ? "hero-dot is-active" : "hero-dot"}
              aria-label={`Show ${slide.title}`}
              aria-pressed={index === activeSlide}
              onClick={() => showSlide(index)}
            />
          ))}
        </div>
        <button
          className="hero-pause"
          type="button"
          onClick={() => setPaused((value) => !value)}
          aria-label={paused ? "Resume background slideshow" : "Pause background slideshow"}
        >
          {paused ? "PLAY" : "PAUSE"}
        </button>
      </div>
      <div className="hero-foot"><span>TRAVEL THROUGH US.</span><span>DISCOVER. ESCAPE. EXPERIENCE.</span></div>
    </section>
  );
}

export default function App() {
  const pathname = window.location.pathname;
  if (/^\/(about|services|trips|contact)\/?$/.test(pathname)) return <SitePages />;
  if (pathname === "/privacy-centre" || pathname === "/privacy-centre/") return <PrivacyCentre />;
  if (/^\/(faq|booking-process|cancellation-policy|privacy)\/?$/.test(pathname)) return <HelpPages />;
  if (pathname === "/gallery" || pathname === "/gallery/") return <GalleryExplorePage />;
  if (pathname === "/staff/gallery/editorial" || pathname === "/staff/gallery/editorial/") return <GalleryEditorialDashboard />;
  const galleryStoryMatch = pathname.match(/^\/gallery\/stories\/(\d+)\/?$/);
  if (galleryStoryMatch) return <GalleryStoryDetailPage storyId={galleryStoryMatch[1]} />;
  if (pathname === "/account" || pathname === "/account/") return <CustomerAccount />;
  if (pathname === "/forgot-password" || pathname === "/forgot-password/") return <PasswordResetPage />;
  if (pathname === "/reset-password" || pathname === "/reset-password/") return <PasswordResetPage confirm />;
  if (pathname === "/wishlist" || pathname === "/wishlist/") return <WishlistPage accessToken={sessionStorage.getItem("xgs_access")} />;
  if (pathname === "/partner/onboarding" || pathname === "/partner/onboarding/") return sessionStorage.getItem("xgs_access") ? <PartnerVerificationWorkspace accessToken={sessionStorage.getItem("xgs_access") || ""} /> : <main className="site-shell"><section className="intro-section"><div><p className="eyebrow">PARTNER CENTRE</p><h2>Sign in to continue</h2><p className="intro-copy">Please sign in to access your partner verification application.</p><a className="primary-button" href="/account">Go to account</a></div></section></main>;
  if (pathname === "/staff/partner/onboarding" || pathname === "/staff/partner/onboarding/") return sessionStorage.getItem("xgs_access") ? <PartnerVerificationWorkspace accessToken={sessionStorage.getItem("xgs_access") || ""} staffMode /> : <main className="site-shell"><section className="intro-section"><div><h2>Staff sign-in required</h2><a className="primary-button" href="/account">Go to account</a></div></section></main>;
  if (pathname === "/partner/gallery" || pathname === "/partner/gallery/") return <GalleryStoryEditor />;
  const destinationMatch = pathname.match(/^\/destinations\/([^/]+)\/?$/);
  if (destinationMatch || pathname === "/destinations" || pathname === "/destinations/") return <DestinationExplorer />;
  const collectionMatch = pathname.match(/^\/collections\/([^/]+)\/?$/);
  if (collectionMatch) return <DestinationExplorer />;
  const partnerMatch = pathname.match(/^\/partners\/([^/]+)\/?$/);
  if (partnerMatch) return <PublicPartnerProfile slug={decodeURIComponent(partnerMatch[1])} />;

  return (
    <main className="site-shell">
      <header className="topbar">
        <a className="wordmark" href="/" aria-label="XGetawaySX home"><span className="wordmark-x">X</span>GETAWAYS<span className="wordmark-x">X</span></a>
        <nav aria-label="Main navigation"><a href="/about/">About</a><a href="/trips/">Trips</a><a href="/services/">Services</a><a href="#partner-discovery">Partners</a><a href="#destinations">Destinations</a><a href="/gallery/">Gallery</a><a href="/contact/">Contact</a></nav>
        <a className="nav-cta" href="/account">My account <ArrowRight size={16} /></a>
      </header>
      <HeroSlideshow />
      <VoiceOver />
      <section className="intro-section" id="about">
        <div><p className="eyebrow">A DIFFERENT WAY TO GET AWAY</p><h2>Find the place.<br />Make the story.</h2></div>
        <p className="intro-copy">Discover destinations, accommodation and experiences. Plan your own escape or let XGetawaySX help shape a getaway around what matters to you.</p>
      </section>
      <SocialTravelPromotion />
      <section className="category-section" id="trips">
        <div className="section-heading"><div><p className="eyebrow">FIND YOUR KIND OF ESCAPE</p><h2>Explore by experience</h2></div><a href="/account">Start planning <ArrowRight size={16} /></a></div>
        <div className="category-grid">{categories.map((category,index)=><a className="category-card" key={category.title} href="/trips/" aria-label={`Explore ${category.title} getaways`} style={{ backgroundImage: `linear-gradient(180deg,rgba(7,25,43,.12) 0%,rgba(7,25,43,.22) 34%,rgba(7,25,43,.88) 100%),url("${category.image}")`, backgroundPosition: `center, ${category.position}` }}><span className="category-number">{String(index+1).padStart(2,"0")} <span>GETAWAY STYLE</span></span><div className="category-card-copy"><h3>{category.title}</h3><p>{category.text}</p></div><span className="category-arrow"><ArrowRight size={18}/></span></a>)}</div>
      </section>
      <section className="feature-band" id="partners">
        <div className="feature-icon"><Compass size={26} /></div>
        <div><p className="eyebrow">FOR TOURISM BUSINESSES & FAMILY HOSTS</p><h2>Be part of the journey.</h2><p>Bring your place, service or experience to a growing travel community.</p></div>
        <a className="primary-button" href="mailto:partners@xgetawaysx.co.za">Partner with us <ArrowRight size={17} /></a>
      </section>
      <section className="partner-discovery-section" id="partner-discovery">
        <div className="partner-discovery-intro"><p className="eyebrow">FIND YOUR NEXT EXPERIENCE</p><h2>Discover approved partners.</h2><p>Search places and experiences by name, category or destination.</p></div>
        <PartnerDiscovery />
      </section>
      <HomeDestinationPreview />
      <section className="gallery-teaser" id="gallery">
        <div><p className="eyebrow">THE PEOPLE & PLACES BEHIND THE PICTURE</p><h2>Every picture tells a story.</h2><p>Discover the history and character behind our approved partner places and experiences.</p></div>
        <div className="gallery-mark"><Heart size={28} /><span>STORIES THAT<br />TAKE YOU PLACES</span><MapPin size={18} /></div>
      </section>
      <section className="gallery-live-preview" aria-label="Approved partner gallery"><GalleryPartnerGrid /></section>
      <footer><span>© {new Date().getFullYear()} XGetawaySX</span><strong>TRAVEL THROUGH US.</strong><span>Discover. Escape. Experience.</span><a href="/account">Customer account</a></footer>
    </main>
  );
}
