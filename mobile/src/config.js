// Where the FastAPI backend lives.
// While developing, Expo Go knows the IP address of the PC that runs `expo start`,
// and the backend runs on that same PC (port 8000), so we reuse that address.
// If it does not work, put the address by hand: "http://192.168.x.x:8000"
import Constants from "expo-constants";

const MANUAL_API_URL = "";

const devHost = Constants.expoConfig?.hostUri?.split(":")[0];

export const API_URL = MANUAL_API_URL || `http://${devHost ?? "localhost"}:8000`;
