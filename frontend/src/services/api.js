import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8001",
});

export const discoverIMAP = async (payload) => {
  const response = await api.post(
    "/shadow-vendors/discover-imap",
    payload
  );

  return response.data;
};