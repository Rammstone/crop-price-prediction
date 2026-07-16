import './Header.css'

import Logo from "../images/Logo2.png"

export function Header(){
    return (
        <div id = "Header">
            <img id="Logo" src={Logo} />
            <nav id="navigator">
                <a href="/">Home</a>
                <a href="/crops">Crops</a>
                <a href="/prediction">Price Prediction</a>
            </nav>
        </div>
    )
}