import upArrowImg from '../images/up_arrow.png'
import fadedUpArrowImg from '../images/faded_up_arrow.png'
import downArrowImg from '../images/down_arrow.png'
import fadedDownArrowImg from '../images/faded_down_arrow.png'

import './Buttons.css';

export function UpBtn({count, setCount}){
    return( count === 0 ? <img id="FdUpBtn" src={fadedUpArrowImg}/> : <img id="UpBtn" src={upArrowImg} onClick={()=>{setCount(count - 1); console.log(count)}}/>)
}

export function DownBtn({count, setCount, maxlen}){
    return( count >= maxlen-1 ? <img id="FdDownBtn" src={fadedDownArrowImg}/> : <img id="DownBtn" src={downArrowImg} onClick={()=>{setCount(count + 1); console.log(count)}}/>)
}