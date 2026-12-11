import { Composition } from "remotion";
import { Reel, reelSchema } from "./Reel";
// 1080x1920 @30fps. Edit defaultProps (or pass --props='{"lines":[...]}') to change copy without touching code.
export const Root = () => (
  <Composition id="Reel" component={Reel} width={1080} height={1920} fps={30} durationInFrames={270}
    defaultProps={{ lines: ["Stop editing by hand.", "1. Write the script.", "2. Let Claude cut it.", "Follow for part 2"],
                    accent: "#ff2d55", bg: "#0d0d0f" }} />
);
export { reelSchema };
