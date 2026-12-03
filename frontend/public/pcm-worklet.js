/* Microphone capture: batched Float32 samples. Conversion to PCM16/16k is in VoicePage. */
class JalrakshakCapture extends AudioWorkletProcessor {
  constructor(){super();this.buffer=new Float32Array(4096);this.index=0;}
  process(inputs){const input=inputs[0]?.[0];if(input){for(let i=0;i<input.length;i++){
      this.buffer[this.index++]=input[i];
      if(this.index===this.buffer.length){this.port.postMessage(this.buffer);this.buffer=new Float32Array(4096);this.index=0;}
    }}return true;
  }
}
registerProcessor('jr-mic-capture',JalrakshakCapture);
