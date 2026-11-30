import { useEffect, useState } from "react";
import { ArrowUpRight, MapPin } from "lucide-react";

type Destination = {
  name: string;
  slug: string;
  introduction?: string;
  description?: string;
  city?: string;
  province?: string;
  country?: string;
};

const API_BASE = (import.meta as ImportMeta & { env: Record<string, string | undefined> }).env.VITE_API_BASE_URL ?? "";
const destinationImages = [
  "https://images.unsplash.com/photo-1516026672322-bc52d61a55d5?auto=format&fit=crop&w=1000&q=85",
  "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1000&q=85",
  "https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=1000&q=85",
];

export default function HomeDestinationPreview() {
  const [destinations, setDestinations] = useState<Destination[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    fetch(`${API_BASE}/api/v1/partners/destinations/`, { signal: controller.signal })
      .then(async response => {
        if (!response.ok) throw new Error("Destination list unavailable");
        const data = await response.json();
        const items = Array.isArray(data) ? data : data.results;
        if (Array.isArray(items)) setDestinations(items.slice(0, 3));
      })
      .catch(error => {
        if (error instanceof Error && error.name !== "AbortError") setDestinations([]);
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, []);

  return (
    <section className="home-destination-preview" aria-labelledby="home-destination-title">
      <div className="home-destination-heading">
        <div><p className="eyebrow">SOUTH AFRICA, OPEN TO DISCOVERY</p><h2 id="home-destination-title">A new place. A different perspective.</h2><p>Explore destination guides and discover the approved local experiences that bring each place to life.</p></div>
        <a className="home-destination-all" href="/destinations/">All destinations <ArrowUpRight size={17}/></a>
      </div>
      {loading ? (
        <div className="home-destination-grid" aria-label="Loading destination guides">
          {[0, 1, 2].map(index => <div className="home-destination-skeleton" key={index}/>)}
        </div>
      ) : destinations.length ? (
        <div className="home-destination-grid">
          {destinations.map((destination, index) => (
            <a className="home-destination-card" href={`/destinations/${encodeURIComponent(destination.slug)}/`} key={destination.slug} style={{ backgroundImage: `linear-gradient(180deg,rgba(7,25,43,.05) 0%,rgba(7,25,43,.78) 100%),url("${destinationImages[index % destinationImages.length]}")` }}>
              <span className="home-destination-location"><MapPin size={13}/>{[destination.province, destination.country].filter(Boolean).join(" · ") || "South Africa"}</span>
              <div><h3>{destination.name}</h3><p>{destination.introduction || destination.description || "Discover local places and experiences."}</p><strong>Explore destination <ArrowUpRight size={16}/></strong></div>
            </a>
          ))}
        </div>
      ) : (
        <div className="home-destination-empty"><div><strong>Destination guides are taking shape.</strong><p>Our destination collection is being prepared. Explore the directory as new guides are added.</p></div><a href="/destinations/">Explore the directory <ArrowUpRight size={16}/></a></div>
      )}
    </section>
  );
}
