import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
export const reelSchema = null;
type Props = { lines: string[]; accent: string; bg: string };
// One idea per beat, hard cuts between beats, fast spring-in (no slow constant easing = the "AI slideshow" look).
const Beat: React.FC<{ text: string; accent: string; first: boolean }> = ({ text, accent, first }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = first ? 1 : spring({ frame: f, fps, config: { damping: 14, stiffness: 180 } }); // frame 0 of beat 1 = thumbnail, fully visible
  const y = interpolate(s, [0, 1], [90, 0]);
  const [head, ...rest] = text.split(" ");
  return (
    <AbsoluteFill style={{ padding: "288px 192px 672px 120px", justifyContent: "center" }}>
      <div style={{ transform: `translateY(${y}px)`, opacity: s, fontFamily: "Poppins, sans-serif", fontWeight: 800,
                    fontSize: 132, lineHeight: 1.03, letterSpacing: "-0.03em", color: "white" }}>
        {head} <span style={{ color: accent }}>{rest.join(" ")}</span>
      </div>
    </AbsoluteFill>
  );
};
export const Reel: React.FC<Props> = ({ lines, accent, bg }) => {
  const f = useCurrentFrame(); const { durationInFrames } = useVideoConfig();
  const per = Math.floor(durationInFrames / lines.length);
  return (
    <AbsoluteFill style={{ backgroundColor: bg }}>
      <div style={{ position: "absolute", top: 0, left: 0, height: 14, background: accent, width: `${(f / durationInFrames) * 100}%` }} />
      {lines.map((t, i) => (
        <Sequence key={i} from={i * per} durationInFrames={i === lines.length - 1 ? durationInFrames - i * per : per}>
          <Beat text={t} accent={accent} first={i === 0} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
