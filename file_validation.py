#!/usr/bin/env python
'''
handles mediaconch file validation
'''
import pathlib
import util
import subprocess
import logging
import time
import traceback


logger = logging.getLogger(__name__)


def detect_video_stream(file):
    '''
    detects if a file has a video stream
    '''
    try:
        logger.info("detecting if video stream exists in file")
        cmd = "ffprobe -v error -select_streams v -show_entries stream=codec_type -of csv=p=0 " + str(file)
        logger.info("running ffprobe with below command:")
        logger.info(f"{cmd}")
        output = subprocess.run(cmd, capture_output=True, shell=True)
        if not output.returncode == 0:
            logger.error("there was an error detecting video in that file...")
            return False
        else:
            output = output.stdout.decode("utf-8")
            if "video" in output:
                logger.info("video detected")
                return True
            logger.info("no video detected")
            return False
    except Exception as e:
        logger.error("there was an issue running ffmpeg")
        logger.error(traceback.format_exc())
        return False




def detect_video_codec(file, kwvars):
    '''
    detects if video codec is valid for presevration
    ProRes/ ProResHD
    DNxHD/ DNxHR
    h.264
    JPEG2000
    '''
    logger.info("checking for valid preservation video codec in file")
    mediaconch_video_policy = kwvars.config.mediaconch.accepted_video_codecs_policy
    logger.info("checking for valid video codec in file")
    logger.debug("mediaconch -p " + str(mediaconch_video_policy) + " " + str(file))
    output = subprocess.run('mediaconch -p ' + str(mediaconch_video_policy) + " " + str(file),
                            capture_output=True, shell=True)
    time.sleep(1)
    logger.debug(output.stdout.decode('utf-8'))
    stdout = output.stdout.decode('utf-8')
    if stdout.startswith('pass'):
        logger.info('file contains valid preservation video codec')
        return True
    elif stdout.startswith('Usage'):
        logger.error(stdout)
        raise RuntimeError("There was a problem running MediaConch")
    else:
        logger.info('file does not contain valid video preservation codec')
        logger.info('this file or set of files will be re-encoded with JPEG2000')
        return False


def detect_pcm(file, kwvars):
    '''
    uses MediaConch to detect if file contains pcm audio
    '''
    mediaconch_pcm_policy = kwvars.config.mediaconch.pcm_in_file_policy
    logger.info("checking for PCM audio in file")
    logger.info("%s",file)
    logger.debug("mediaconch -p " + str(mediaconch_pcm_policy) + " " + str(file))
    #output = subprocess.run(['mediaconch','-p',str(mediaconch_pcm_policy),str(file)],capture_output=True,shell=True)
    output = subprocess.run('mediaconch -p ' + str(mediaconch_pcm_policy) + " " + str(file),
                            capture_output=True, shell=True)
    logger.debug(output.stdout.decode('utf-8'))
    stdout = output.stdout.decode('utf-8')
    if stdout.startswith('pass'):
        logger.info("file detected with PCM audio")
        return True
    elif stdout.startswith("Usage"):
        logger.error(stdout)
        raise RuntimeError("there was a problem running MediaConch")
    else:
        logger.info("file does not contain PCM audio")
        logger.info("this file or set of files will be re-encoded with PCM")
        return False


def load_mediaconch_policies(kwvars):
    '''
    loads policies from folder in config file
    '''
    true_parent = pathlib.Path(kwvars.config.mediaconch.input_policies)
    childs = true_parent.glob('**/*.xml')
    mediaconch_policies = []
    for child in childs:
        if str(child.parent) == str(true_parent):
            mediaconch_policies.append(child)
    if not mediaconch_policies:
        logger.error("no mediaconch policies found at config path: %s", str(kwvars.config.mediaconch.input_policies))
        return False
    return mediaconch_policies

def validate_output(accession, files, kwvars):
    '''
    validates output video files

    logger.info("validating derivative files for %s", accession)
    for file in files:
        if "_pres" in str(file) and not kwvars.input_validation:
            #skip _pres file if input file(s) not validated
            #continue in this context means (move to next iteration of containing loop)
            continue
        if file.suffix == ".mov":
            logger.info("validating %s against mediaconch policy %s", (file, kwvars.accession_mediaconch_policy))
        #elif file.suffix == "_mezz.mxf":
            #logger.info("validating %s against mediaconch policy %s", (file, kwvars.config.mediaconch.mezz_policy))
        elif file.suffix == ".mp4":
            if "_wm" in str(file):
                logger.info("validating %s against mediaconch policy %s", (file, kwvars.config.mediaconch.wm_policy))
            elif "_tc" in str(file):
                logger.info("validating %s against mediaconch policy %s", (file, kwvars.config.mediaconch.tc_policy))
        elif file.suffix == ".mpg":
            logger.info("validating %s against mediaconch policy %s", (file, kwvars.config.mediaconch.dvd_policy))
    '''
    logger.debug("output validation not yet implemented")
    return True

def validate_input(accession, files, kwvars):
    '''
    validates input video files
    '''
    if not kwvars.accession_mediaconch_policy or kwvars.reset_mediaconch_policy is True:
        mediaconch_policies = load_mediaconch_policies(kwvars)
    else:
        mediaconch_policies = [kwvars.accession_mediaconch_policy]
    policy_passes = []
    for file in files:
        for policy in mediaconch_policies:
            logger.info("testing %s against %s", str(file), str(policy))
            output = subprocess.run(['mediaconch','-p',policy,file], capture_output=True)
            if not output.stdout.decode('utf-8').startswith("pass"):
                logger.debug("mediaconch input validation failed for: %s", str(file))
                logger.debug(str(output.stdout.decode('utf-8')))
            else:
                logger.info("mediaconch input validation passed for: %s", str(file))
                logger.debug(str(output.stdout.decode('utf-8')))
                policy_passes.append(file)
                break
    if len(policy_passes) == len(files):
        logger.info("mediaconch input validation passed for %s", str(accession))
        logger.info("input/output mediaconch policy is %s", str(policy))
        accession_mediaconch_policy = policy
        return accession_mediaconch_policy
    else:
        logger.error("mediaconch unable to pass input validation for accession %s", str(accession))
        return False

def main():
    '''
    do the thing
    '''

if __name__ == "__main__":
    main()
