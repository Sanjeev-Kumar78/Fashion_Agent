import Home from "./components/Home";
import Signin from "./components/Signin";
import Signup from "./components/Signup";
import About from "./components/About";

const App = () => {
  const path = typeof window !== "undefined" ? window.location.pathname : "/";

  if (path === "/signin") return <Signin />;
  if (path === "/signup") return <Signup />;
  if (path === "/about") return <About />;

  return <Home />;
};

export default App;
